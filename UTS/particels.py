import pygame
import numpy as np
import math

from config import (
    PARTICLE_COUNT,
    SPRING_STRENGTH,
    FRICTION,
    CAMERA_DISTANCE,
    FIELD_OF_VIEW,
    CYAN,
    BLUE,
    WHITE,
    PURPLE,
    HEART_PINK,
)


class ParticleSystem:

    def __init__(self, width, height):
        self.width = width
        self.height = height

        self.positions = np.random.uniform(
            -100,
            100,
            (PARTICLE_COUNT, 3)
        )

        self.velocities = np.zeros(
            (PARTICLE_COUNT, 3)
        )

        self.targets = np.zeros(
            (PARTICLE_COUNT, 3)
        )

        self.current_mode = "IDLE"
        self.rotation = 0

        self.set_mode("IDLE")

    def create_sphere(self, count=PARTICLE_COUNT, sphere_radius=125):
        index = np.arange(count)
        golden_angle = math.pi * (3 - math.sqrt(5))
        y = 1 - (index / max(count - 1, 1)) * 2
        circle_radius = np.sqrt(1 - y * y)
        theta = golden_angle * index
        x = np.cos(theta) * circle_radius
        z = np.sin(theta) * circle_radius

        points = np.column_stack((x, y, z))

        return points * sphere_radius

    def create_saturn(self):

        count = PARTICLE_COUNT
        body_count = int(count * 0.65)
        ring_count = count - body_count
        self.saturn_body_count = body_count

        body = self.create_sphere(body_count)

        ring_index = np.arange(ring_count)
        angles = ring_index * (math.pi * (3 - math.sqrt(5)))
        ring_radius = np.empty(ring_count)

        inner_ring_count = ring_count // 2
        ring_bands = (
            (0, inner_ring_count, 150, 178),
            (inner_ring_count, ring_count, 195, 235),
        )

        for start, end, inner_radius, outer_radius in ring_bands:
            area_samples = np.random.uniform(0, 1, end - start)
            ring_radius[start:end] = np.sqrt(
                inner_radius**2
                + area_samples * (outer_radius**2 - inner_radius**2)
            )
        ring_y = np.random.uniform(-2.5, 2.5, ring_count)
        ring_x = np.cos(angles) * ring_radius
        ring_z = np.sin(angles) * ring_radius

        tilt = math.radians(24)
        cosine = math.cos(tilt)
        sine = math.sin(tilt)
        ring = np.column_stack((
            ring_x,
            ring_y * cosine - ring_z * sine,
            ring_y * sine + ring_z * cosine,
        ))

        return np.vstack((body, ring))

    def create_explosion(self):
        directions = np.random.normal(
            0,
            1,
            (PARTICLE_COUNT, 3)
        )

        lengths = np.linalg.norm(
            directions,
            axis=1,
            keepdims=True
        )

        directions = directions / np.maximum(lengths, 0.0001)

        distances = np.random.uniform(
            430,
            430,
            (PARTICLE_COUNT, 1)
        )

        return directions * distances

    def create_heart(self):
        curve_steps = max(PARTICLE_COUNT * 20, 10096)
        curve_t = np.linspace(0, 2 * math.pi, curve_steps + 1)
        curve_x = 16 * np.sin(curve_t) ** 3
        curve_y = (
            13 * np.cos(curve_t)
            - 5 * np.cos(2 * curve_t)
            - 2 * np.cos(3 * curve_t)
            - np.cos(4 * curve_t)
        )

        segment_lengths = np.hypot(
            np.diff(curve_x),
            np.diff(curve_y),
        )
        distances = np.concatenate(([0], np.cumsum(segment_lengths)))
        sample_distances = np.arange(PARTICLE_COUNT) * (
            distances[-1] / PARTICLE_COUNT
        )
        heart_x = np.interp(sample_distances, distances, curve_x)
        heart_y = np.interp(sample_distances, distances, curve_y)

        heart_x -= (heart_x.max() + heart_x.min()) / 2
        heart_y -= (heart_y.max() + heart_y.min()) / 2

        return np.column_stack((
            heart_x * 8,
            -heart_y * 7,
            np.random.uniform(-4, 4, PARTICLE_COUNT),
        ))

    def create_idle(self):
        return self.create_sphere() * 0.7

    def set_mode(self, mode):
        if mode == self.current_mode:
            return

        if mode == "FIST":
            self.targets = self.create_saturn()
        elif mode == "OPEN_PALM":
            self.targets = self.create_explosion()
        elif mode == "HEART":
            self.targets = self.create_heart()
        else:
            self.targets = self.create_idle()

        self.current_mode = mode

    def update(self, anchor):

        anchor_x, anchor_y = anchor

        difference = self.targets - self.positions
        difference[:, 0] += anchor_x
        difference[:, 1] += anchor_y

        self.velocities += difference * SPRING_STRENGTH

        self.velocities *= FRICTION

        self.positions += self.velocities

        if self.current_mode != "HEART":
            self.rotation += 0.002

    def project_3d(self):
        angle = 0 if self.current_mode == "HEART" else self.rotation

        cosine = math.cos(angle)
        sine = math.sin(angle)

        x = self.positions[:, 0]
        y = self.positions[:, 1]
        z = self.positions[:, 2]

        rotated_x = x * cosine - z * sine
        rotated_z = x * sine + z * cosine
        depth = CAMERA_DISTANCE + rotated_z
        depth = np.maximum(depth, 1)

        scale = FIELD_OF_VIEW / depth

        screen_x = (
            self.width / 2
            + rotated_x * scale
        )

        screen_y = (
            self.height / 2
            + y * scale
        )

        return screen_x, screen_y, depth

    # Menggambar semua partikel
    def draw(self, screen):
        screen_x, screen_y, depth = self.project_3d()

        for index in range(PARTICLE_COUNT):

            x = int(screen_x[index])
            y = int(screen_y[index])

            if (
                x < 0 or x >= self.width
                or y < 0 or y >= self.height
            ):
                continue

            scale = FIELD_OF_VIEW / depth[index]

            radius = max(
                1,
                min(4, int(2.5 * scale))
            )

            if self.current_mode == "FIST":
                if index >= self.saturn_body_count:
                    color = PURPLE
                else:
                    color = BLUE
            elif self.current_mode == "OPEN_PALM":
                color = CYAN
            elif self.current_mode == "HEART":
                color = HEART_PINK
            else:
                color = WHITE

            pygame.draw.circle(
                screen,
                color,
                (x, y),
                radius
            )