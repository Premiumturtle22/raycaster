from map import Map
map = Map()
import math

class Ray:

    def __init__(self, posX, posY, angle):
        self.posX = posX
        self.posY = posY
        self.degreeAngle = angle
        self.angle = math.radians(angle)
        self.epsilon = 0.000005
        try:
            self.tanAngle = math.tan(self.angle)
        except ZeroDivisionError:
            self.tanAngle = None

    def getVectors(self):

        return math.cos(self.angle), math.sin(self.angle)

    def fireRay(self):
        xVector, yVector = self.getVectors()
        
        # Check horizontal grid lines:

        if not abs(self.degreeAngle) < self.epsilon and not abs(self.degreeAngle-180) < self.epsilon:

        # Find first intersection point (a):

        # Facing up
            if yVector < 0:
                newY = self.posY // map.gridSize *  map.gridSize - 0.01
                stepY = -map.gridSize

            else:
                newY = self.posY // map.gridSize * map.gridSize + map.gridSize
                stepY = map.gridSize
            
            stepX = stepY/self.tanAngle
            if xVector > 0:
                newX = self.posX + abs((self.posY - newY) / self.tanAngle)
            elif xVector < 0:
                newX = self.posX - abs((self.posY - newY) / self.tanAngle)
            else:
                newX = self.posX

            gridX, gridY = map.getGridPos(newX, newY)
            
            while not map.isWall(gridX, gridY):
                newX += stepX
                newY += stepY
                gridX = map.getGridPosX(newX)
                if stepY < 0:
                    gridY -= 1
                else:
                    gridY += 1
                # gridX, gridY = map.getGridPos(newX, newY)

            wallValue = map.getLight(gridX, gridY)

            distanceHorizontal = abs((self.posY - newY) / yVector)
            offset = newX % map.gridSize

        else:
            distanceHorizontal = 9999

        

        # Check vertical grid lines:

        # Find first intersection point (a):

        # Facing left

        if not abs(self.degreeAngle-90) < self.epsilon and not abs(self.degreeAngle-270) < self.epsilon:

            if xVector < 0:
                newX = self.posX // map.gridSize * map.gridSize - 0.01
                stepX = -map.gridSize
            else:
                newX = self.posX // map.gridSize * map.gridSize + map.gridSize
                stepX = map.gridSize

            stepY = stepX * self.tanAngle

            # Make not happen if 0 / 180 degree
            if yVector > 0:
                newY = self.posY + abs((self.posX - newX) * self.tanAngle)
            elif yVector < 0:
                newY = self.posY - abs((self.posX - newX) * self.tanAngle)
            else:
                newY = self.posY

            gridX, gridY = map.getGridPos(newX, newY)
            
            while not map.isWall(gridX, gridY):
                newX += stepX
                newY += stepY
                if stepX < 0:
                    gridX -=1
                else:
                    gridX +=1

                gridY = map.getGridPosY(newY)

            wallValueV = map.getLight(gridX, gridY)


            distanceVertical = abs((self.posX - newX) / xVector)
            if distanceVertical < distanceHorizontal:
                offset = newY % map.gridSize
            

        else:

            distanceVertical = 9999
        
        offset = math.floor(offset)
        if distanceHorizontal < distanceVertical:
            return distanceHorizontal, offset, wallValue
        else:
            return distanceVertical, offset, wallValueV





