import math

class Player:

    def __init__(self):
        
        self.posX = 80
        self.posY = 80
        self.radius = 4
        self.angle = 0
        self.speed = 150
        self.colour = (0, 255, 0)
        self.fov = 60
        self.halfFov = self.fov/2
        


    def getVectors(self):

        angle = math.radians(self.angle)
        return math.cos(angle), math.sin(angle)

