import pygame
import time

pygame.mixer.init()
pygame.mixer.music.load("alarm.mp3")

print("Playing alarm...")
pygame.mixer.music.play()

time.sleep(5)

pygame.mixer.music.stop()
print("Done")
