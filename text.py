# text class

import pygame
class Text:

    def __init__(self, x, y, text, fontFamily ='Arial', size=36, colour=(255,255,255)):
        self.x = x
        self.y = y
        self.text = text
        self.fontFamily = fontFamily 
        self.size = size
        self.colour = colour



        self.font = pygame.font.SysFont(fontFamily , size)
        self.surface = self.font.render(text, True, colour)
        


    
