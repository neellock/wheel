import pygame, sys
from random import randint, random
import random
import tkinter as tk
from tkinter import messagebox

pygame.init()
# Agrandir légèrement la fenêtre
pygame.mixer.init()
spin_sound = pygame.mixer.Sound("spin.mp3")
spin_sound.set_volume(0.5)   # volume entre 0 et 1

screen = pygame.display.set_mode((1900, 1050))
clock = pygame.time.Clock()


defis_speciaux = ["Mot des parents", "Tu es HPI ! Tu peux sauter une classe !", "Mime", "Chant"]
probabilite_defi = 0.10  # 10/100

# ---------------------------------------
# Dictionnaire des couleurs → matières
# ---------------------------------------

color_to_subject = {
    (255, 0, 59): "NSI",
    (39, 114, 166): "Maths",
    (221,233,241): "HLP",
    (205,172,121): "Physique-Chimie",
    (109,65,42): "SVT",
    (239,218,91): "HGGSP",
    (123,183,224): "Espagnol",
    (2,33,53): "Anglais",
    (191,220,128): "Histoire-Géo",
    (22,166,55): "EPS",
    (173,121,91): "Philosophie/Français",
    (9,93,64): "Allemand",
    (163,10,96): "Arts Plastiques",
    (86,2,22): "SES",
    (122,14,75): "CAV",
    (131,3,33): "AMC"
}

# Chargement de la roue
wheel = pygame.image.load("wheel11.png").convert_alpha()
window_center = screen.get_rect().center

# Variables liées à la rotation
# Start with the wheel rotated by 90 degrees (clockwise)
angle = -90
rotating = False
start_time = 0
rotation_duration = 0
rotation_speed = 0       # Vitesse instantanée
initial_speed = 15       # Vitesse de départ lors du clic

# ---------------------------------------
# Bouton
# ---------------------------------------
button_w, button_h = 160, 40
font = pygame.font.SysFont(None, 35)

# Triangle indicateur
triangle_w, triangle_h = 48, 36
triangle_padding = 10

running = True
subject_to_display = None  # matière finale une fois la roue arrêtée
has_spun = False  # devient True après le premier lancement (évite popup immédiat)

def afficher_popup(defi):
    # --- Fenêtre principale ---
    popup = tk.Tk()
    popup.title("Défi Spécial !")

    # Grande fenêtre
    popup.geometry("600x400")
    popup.configure(bg="#ffe680")  # fond jaune pastel

    # --- Canvas pour les confettis ---
    canvas = tk.Canvas(popup, width=600, height=350, bg="#ffe680", highlightthickness=0)
    canvas.pack()

    # --- Texte principal ---
    texte = canvas.create_text(
        300, 80,
        text=f"DÉFI SPÉCIAL ! \n\n{defi}",
        font=("Arial", 30, "bold"),
        fill="#d4006e"
    )

    # --- Génération des confettis ---
    confettis = []
    couleurs = ["#ff0066", "#00ccff", "#00ff88", "#ffcc00", "#ff6600", "#cc00ff"]

    for _ in range(50):
        x = random.randint(0, 600)
        y = random.randint(-200, 0)
        size = random.randint(5, 10)
        color = random.choice(couleurs)
        c = canvas.create_oval(x, y, x+size, y+size, fill=color, outline="")
        confettis.append((c, size, random.uniform(1, 4)))  # (id, taille, vitesse)

    def animer_confettis():
        for c, size, speed in confettis:
            canvas.move(c, 0, speed)
            pos = canvas.coords(c)
            if pos[1] > 350:
                x = random.randint(0, 600)
                canvas.coords(c, x, -10, x + size, 0)
        popup.after(50, animer_confettis)   # rappel toutes les 50 ms
    
    animer_confettis()
    # --- Bouton fermer ---
    bouton = tk.Button(
        popup,
        text="Fermer",
        font=("Arial", 18),
        bg="#ff66aa",
        fg="white",
        command=popup.destroy
    )
    bouton.pack(pady=10)

    popup.mainloop()



while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if button_rect.collidepoint(event.pos):

                # Lance une nouvelle rotation
                rotating = True
                subject_to_display = None
                rotation_duration = randint(2000, 5000)  # entre 2 et 7 sec
                print("Durée de rotation :", rotation_duration)
                start_time = pygame.time.get_ticks()
                rotation_speed = initial_speed
                spin_sound.play(-1)  # -1 = boucle en continu pendant la rotation
                has_spun = True

    # ---------------------------------------
    # Mécanique de rotation avec décélération
    # ---------------------------------------
    if rotating:
        elapsed = pygame.time.get_ticks() - start_time

        if elapsed >= rotation_duration:
            # Décélération progressive
            rotation_speed *= 0.97

            if rotation_speed < 0.1:   # seuil d'arrêt
                rotation_speed = 0
                rotating = False
                spin_sound.stop()

        angle -= rotation_speed

    # ---------------------------------------
    # Rotation de la roue
    # ---------------------------------------
    rotated = pygame.transform.rotate(wheel, angle)
    rect = rotated.get_rect(center=window_center)

    # ---------------------------------------
    # Calcul triangle
    # ---------------------------------------
    wheel_radius = wheel.get_height() / 2
    tri_cx = window_center[0]
    tri_bottom_y = int(window_center[1] - wheel_radius - triangle_padding)
    tri_top_y = tri_bottom_y - triangle_h
    half_tw = triangle_w // 2
    triangle_points = [
        (tri_cx - half_tw, tri_top_y),
        (tri_cx + half_tw, tri_top_y),
        (tri_cx, tri_bottom_y)
    ]

    # ---------------------------------------
    # Bouton
    # ---------------------------------------
    button_rect = pygame.Rect(0, 0, button_w, button_h)
    button_rect.center = (window_center[0], window_center[1] + wheel_radius + 60)

    # ---------------------------------------
    # Affichage
    # ---------------------------------------
    screen.fill((30, 30, 30))
    screen.blit(rotated, rect)

    pygame.draw.polygon(screen, (200, 30, 30), triangle_points)
    pygame.draw.polygon(screen, (0, 0, 0), triangle_points, 2)

    pygame.draw.rect(screen, (70, 130, 180), button_rect, border_radius=8)
    pygame.draw.rect(screen, (200, 200, 200), button_rect, 2, border_radius=8)
    txt = font.render("Lancer", True, (255, 255, 255))
    screen.blit(txt, txt.get_rect(center=button_rect.center))

    # Lire couleur pixel sous le triangle (uniquement après au moins un lancement)
    if not rotating and subject_to_display is None and has_spun:
        sample_x = tri_cx
        sample_y = tri_bottom_y + 20

        local_x = sample_x - rect.left
        local_y = sample_y - rect.top

        if 0 <= local_x < rotated.get_width() and 0 <= local_y < rotated.get_height():
            picked_color = rotated.get_at((local_x, local_y))[:3]
            subject = color_to_subject.get(picked_color, "Inconnu")
            subject_to_display = subject
            print("La roue s'est arrêtée sur :", subject)

            if random.random() < probabilite_defi:
                subject_to_display = random.choice(defis_speciaux)
                print("DEFI SPECIAL :", subject_to_display)

                afficher_popup(subject_to_display)



    # Affichage du résultat : coin supérieur droit
    if subject_to_display:
        txt2 = font.render(subject_to_display, True, (255, 255, 0))
        margin = 20
        txt2_x = screen.get_width() - txt2.get_width() - margin
        txt2_y = margin
        screen.blit(txt2, (txt2_x, txt2_y))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
