
class Map:

    def __init__(self):

        self.gridSize = 64
        self.padding = 1

        self.map = [
            [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
            [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,1],
            [1,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
            [1,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
            [1,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,1],
            [1,0,1,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,0,1,1,1,1,1],
            [1,0,1,0,0,0,0,1,0,1,0,1,0,1,0,1,1,0,0,0,1,1,1,1],
            [1,0,1,0,0,0,0,1,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,1],
            [1,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1],
            [1,0,1,0,0,0,0,1,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,1],
            [1,0,0,0,0,0,0,1,0,0,0,0,0,0,0,1,1,0,0,0,1,1,1,1],
            [1,0,0,0,0,0,0,1,1,1,1,0,1,1,1,1,1,1,1,1,1,1,1,1],
            [1,1,1,1,1,1,1,1,1,1,1,0,1,1,1,1,1,1,1,1,1,1,1,1],
            [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
            [1,1,1,1,1,1,0,1,1,1,1,0,1,1,1,1,1,1,1,1,1,1,1,1],
            [1,1,1,1,1,1,0,1,1,1,1,0,1,1,1,1,1,1,1,1,1,1,1,1],
            [1,0,0,0,0,0,0,0,0,1,1,0,1,1,0,0,0,0,0,1,0,0,0,1],
            [1,0,0,0,0,0,0,0,0,0,0,0,1,1,0,0,1,0,0,1,0,0,0,1],
            [1,0,0,0,0,0,0,0,0,1,1,0,1,1,0,0,0,0,0,1,1,0,1,1],
            [1,0,1,0,1,0,0,0,0,1,1,0,0,0,0,0,1,0,0,0,0,0,0,1],
            [1,0,0,1,0,0,0,0,0,1,1,0,1,1,0,0,0,0,0,1,1,0,1,1],
            [1,0,1,0,1,0,0,0,0,1,1,0,1,1,0,0,1,0,0,1,0,0,0,1],
            [1,0,0,0,0,0,0,0,0,1,1,0,1,1,0,0,0,0,0,1,0,0,0,1],
            [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]
        ]

        self.mapWidth = len(self.map[0])
        self.mapHeight = len(self.map)

        self.rawXToGridX = {}
        self.rawYToGridY = {}

        for i in range(self.mapWidth * self.gridSize + 1):
            self.rawXToGridX[i] = int(i//self.gridSize)

        
        for i in range(self.mapHeight * self.gridSize + 1):
            self.rawYToGridY[i] = int(i//self.gridSize)
        

        # self.map = [
        #     [1,1,1,1,1,1,1,1,1,1,1],
        #     [1,1,1,1,1,1,1,1,1,1,1],
        #     [1,1,1,1,1,1,1,1,1,1,1],
        #     [1,1,1,1,1,1,1,1,1,1,1],
        #     [1,1,1,1,1,1,1,1,1,1,1],
        #     [1,1,1,1,1,1,1,1,1,1,1],
        #     [1,1,1,1,1,1,1,1,1,1,1],
        #     [1,1,1,1,1,1,1,1,1,1,1],
        #     [1,1,1,1,1,1,1,1,1,1,1],
        #     [1,1,1,1,1,1,1,1,1,1,1],
        #     [1,1,1,1,1,1,1,1,1,1,1],
        # ]


        self.lightSources = []

        for i in range(4):
            for j in range(4):
                self.lightSources.append({'x': (i) * 8, 'y': (j)*8, 'strength': 10, 'range': 10})

                
        self.strongestLight = 10
        self.bakedMap = self.bakeMap()


    def manhattanDistance(self, pos1, pos2):
        # return the manhattan/taxicab distance of two points

        return (abs(pos1[0]-pos2[0]) + abs(pos1[1]-pos2[1]))
    
    
    def bakeMap(self):
        # bakes the map with light

        newMap = self.map.copy()

        for lightsource in self.lightSources:

            topLeftX = lightsource['x'] - lightsource['range']
            topLeftY = lightsource['y'] - lightsource['range']

            for x in range(lightsource['range']*2+1):
                for y in range(lightsource['range']*2+1):
                    distance = self.manhattanDistance((topLeftX+x, topLeftY+y), (lightsource['x'], lightsource['y']))
                    # lightStrength = lightsource['strength'] - distance
                    if distance == 0:
                        lightStrength = lightsource['strength']
                    else:
                        lightStrength = lightsource['strength'] // distance
                    if self.inRange(topLeftX+x, topLeftY+y):
                        newMap[topLeftY+y][topLeftX+x] = max(lightStrength, newMap[topLeftY+y][topLeftX+x])

        return newMap
    

    def getGridPosX(self, x):
        try:
            return self.rawXToGridX[int(x)]
        except KeyError:
            return 999
        
    def getGridPosY(self, y):
        try:
            return self.rawYToGridY[int(y)]
        except KeyError:
            return 999
    
    def getGridPos(self, x, y):
        try:
            return self.rawXToGridX[int(x)], self.rawYToGridY[int(y)]
        except KeyError:
            return 999, 999
        # return int(x//self.gridSize), int(y//self.gridSize)
    
    def getRelativePos(self, x, y):

        return x % self.gridSize, y % self.gridSize
    
    def inRange(self, gridX, gridY):
        try:
            if gridX < 0 or gridY < 0:
                return False
            if self.map[gridY][gridX] >= 1:
                return self.map[gridY][gridX]
            else:
                return False
        except IndexError:
            # Out of bounds
            return False

    def isWall(self, gridX, gridY):
        try:
            if self.map[gridY][gridX] >= 1:
                return self.map[gridY][gridX]
            else:
                return False
        except IndexError:
            # Out of bounds
            return True
        
    def getLight(self, gridX, gridY):
        try:
            if self.bakedMap[gridY][gridX] >= 1:
                return self.map[gridY][gridX]
            else:
                return 0
        except IndexError:
            # Out of bounds
            return 0
        


if __name__ == "__main__":
    
    map = Map()
    print(map.bakeMap())
