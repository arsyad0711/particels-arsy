import pygame

from config import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    FPS,
    FULLSCREEN,
    PARTICLE_COUNT,
    BACKGROUND,
    WHITE,
    CYAN
)

from gestur import GestureDetector
from particels import ParticleSystem

def main():

    pygame.init()

    if FULLSCREEN:

        screen = pygame.display.set_mode(
            (0, 0),
            pygame.FULLSCREEN
        )

    else:

        screen = pygame.display.set_mode(
            (SCREEN_WIDTH, SCREEN_HEIGHT)
        )
    width, height = screen.get_size()
    camera_preview_width = min(280, width // 3)
    camera_preview_height = camera_preview_width * 3 // 4
    camera_preview_rect = pygame.Rect(
        width - camera_preview_width - 24,
        height - camera_preview_height - 24,
        camera_preview_width,
        camera_preview_height,
    )

    pygame.display.set_caption(
        "arsy - Gesture Particle Engine"
    )

    clock = pygame.time.Clock()

    font = pygame.font.SysFont("Arial", 22)
    small_font = pygame.font.SysFont("Arial", 16)
    title = font.render(
        "Muhammad Arsyad Ridho | 25155202124 | Gesture Particle Engine",
        True,
        CYAN
    )
    particle_info = small_font.render(
        f"PARTICLES: {PARTICLE_COUNT}",
        True,
        WHITE
    )
    controls = small_font.render(
        "ESC: EXIT",
        True,
        CYAN
    )
    status_text = "GESTURE: NO_HAND"
    status = small_font.render(status_text, True, WHITE)
    fps_info = small_font.render("FPS: 0", True, WHITE)
    last_fps_update = 0

    particles = ParticleSystem(width, height)
    detector = None

    running = True
    anchor_x = 0
    anchor_y = 0

    current_gesture = "NO_HAND"

    try:
        detector = GestureDetector()

        print("================================")
        print("Webcam berhasil diaktifkan.")
        print("Tampilkan tangan di depan kamera.")
        print("Tekan ESC untuk keluar.")

        while running:

            clock.tick(FPS)

            for event in pygame.event.get():

                if event.type == pygame.QUIT:

                    running = False

                elif event.type == pygame.KEYDOWN:

                    if event.key == pygame.K_ESCAPE:

                        running = False

            gesture, hand_position = detector.update()
            camera_frame = detector.get_frame()

            current_gesture = gesture
            new_status_text = f"GESTURE: {current_gesture}"
            if new_status_text != status_text:
                status_text = new_status_text
                status = small_font.render(status_text, True, WHITE)

            now = pygame.time.get_ticks()
            if now - last_fps_update >= 250:
                fps_info = small_font.render(
                    f"FPS: {int(clock.get_fps())}",
                    True,
                    WHITE
                )
                last_fps_update = now

            if gesture == "FIST":

                mode = "FIST"

            elif gesture == "ONE":

                mode = "HEART"

            elif gesture == "OPEN_PALM":

                mode = "OPEN_PALM"

            else:

                mode = "IDLE"

            particles.set_mode(mode)

            if gesture != "NO_HAND":
                target_x = (hand_position[0] - 0.5) * 360
                target_y = (0.5 - hand_position[1]) * 260
            else:
                target_x = 0
                target_y = 0

            anchor_x += (target_x - anchor_x) * 0.12
            anchor_y += (target_y - anchor_y) * 0.12

            screen.fill(BACKGROUND)

            particles.update((anchor_x, anchor_y))

            particles.draw(screen)
            screen.blit(title, (25, 25))
            screen.blit(status, (25, 65))
            screen.blit(particle_info, (25, 90))

            screen.blit(fps_info, (25, 115))

            screen.blit(
                controls,
                (25, height - 40)
            )

            if camera_frame is not None:
                frame_height, frame_width = camera_frame.shape[:2]
                camera_image_rect = camera_preview_rect.inflate(-4, -4)
                camera_surface = pygame.image.frombuffer(
                    camera_frame.tobytes(),
                    (frame_width, frame_height),
                    "RGB",
                )
                camera_surface = pygame.transform.smoothscale(
                    camera_surface,
                    camera_image_rect.size,
                )
                pygame.draw.rect(screen, CYAN, camera_preview_rect, 2)
                screen.blit(camera_surface, camera_image_rect.topleft)

            pygame.display.flip()

    finally:
        try:
            if detector is not None:
                detector.close()
        finally:
            pygame.quit()
            print("NEXORA Particle Engine berhasil ditutup.")



if __name__ == "__main__":

    main()