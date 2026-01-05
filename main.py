
import math
from map import Map
from ray import Ray
from player import Player
from random import randint
from text import Text
import threading
player = Player()


map = Map()


screenWidth = 1280
screenHeight = 720

halfScreenWidth = screenWidth//2
halfScreenHeight = screenHeight//2

displayWidth = 1280
displayHeight = 720

angleStep = player.fov/screenWidth
distanceToPlane = screenWidth / 2 * math.tan(math.radians(player.fov/2))

blockColour = (255, 0, 0)
emptyColour = (90, 90, 90)
backgroundColour = (20,20,20)
floorColour = (79, 79, 52)
ceilingColour = (125, 125, 82)


lightRange = 4 # when does the wall begin to fade
darknessRange = 10 # at what point is the wall pitch black
LODFarRange = 96 # when do textures become lower quality far (raw distance)
LODCloseRange = 32 # when do textures become lower quality close up (raw distance)
LODCloseScaling = LODCloseRange // 4
LODToggle = False

drawTextures = True
preRenderTextures = True

renderDistance = 512

verticalOffset = 0

depthList = []


textureResolutionScale = 1


def drawMap():

    for y in range(len(map.map)):
        for x in range(len(map.map[y])):
            if map.map[y][x] == 1:
                colour = blockColour
            else:
                colour = emptyColour

            PositionX = (map.gridSize) * (x)
            PositionY = (map.gridSize) * (y)

            block = pygame.Rect(PositionX, PositionY, map.gridSize, map.gridSize)

            pygame.draw.rect(screen, colour, block)
            pygame.draw.rect(screen, backgroundColour, block, map.padding)


def darken(sprite, percent ):
    # darken a sprite linearly from a percent
    L = int( 255 * percent )
    sprite.fill( (L,L,L), special_flags=pygame.BLEND_RGB_MULT )


def drawWall(x, distance, textureOffset, texture, wallValue):
    # wallColour = [255, 0, 0]
    # gridDistance = distance // map.gridSize
    # if gridDistance >= lightRange:
    #     darknessModifier = max(1 - (gridDistance - lightRange)/darknessRange, 0.05)
    #     wallColour[0] *= darknessModifier

    # if distance > renderDistance:
    #     return

    wallHeight = min((map.gridSize/distance) * distanceToPlane, screenHeight)
    
    # if distance >= LODFarRange and LODToggle:
    #     # qualityReduction = max(1-0.125 * ((distance-LODFarRange) // 8), 0.125)
    #     # texture = pygame.transform.scale(texture, (texture.get_width() * qualityReduction, texture.get_height() * qualityReduction))
    #     textureOffset *= 0.125
    #     texture = lowQualityTextures[int(wallHeight)]
    # elif distance <= LODCloseRange and LODToggle:
    #     # qualityReduction = max(0.25 * (distance // LODCloseScaling), 0.25)
    #     # qualityReduction = 0.25
    #     # texture = pygame.transform.scale(texture, (texture.get_width() * qualityReduction, texture.get_height() * qualityReduction))
    #     textureOffset *= 0.125
    #     texture = lowQualityTextures[int(wallHeight)]
    # else:

    if drawTextures:

        if preRenderTextures:
            texture = preScaledTextures[wallValue][int(wallHeight)]
        
        else:

            texture = pygame.transform.scale(wallTexture, (wallTexture.get_width(), (wallHeight))).convert()
        
        textureRect = pygame.Rect(textureOffset * textureResolutionScale, 0, 1, texture.get_height())
        
        screen.blit(texture, (x, halfScreenHeight - wallHeight/2 + verticalOffset), textureRect)
    else:
        pygame.draw.line(screen, (255, 0, 0), (x, halfScreenHeight - wallHeight/2 + verticalOffset), (x, halfScreenHeight + wallHeight/2 + verticalOffset))


def drawSprite(sprite):

    hx = sprite['x'] - player.posX
    hy = sprite['y'] - player.posY

    p = math.degrees(math.atan2(-hy, hx))

    if p > 360:
        p-= 360
    if p < 0 :
        p+= 360

    leftMost = player.halfFov - player.angle

    q = leftMost - p

    if q > 360:
        q-= 360
    if q < 0 :
        q += 360

    # not in player view
    if q < 0-player.fov//2 or q > player.fov*1.5:
        return

    spriteScreenX = q * (screenWidth / player.fov)
    spriteScreenY = halfScreenHeight

    distance = math.sqrt(hx**2 + hy**2)

    sprite['distance'] = distance

    spriteHeight = min((map.gridSize/distance) * distanceToPlane, screenHeight)
    
    if spriteHeight <= 0:
        return
    
    #displaySprite = pygame.transform.scale(sprite['image'], (spriteHeight, spriteHeight)).convert()
    displaySprite = preRenderedSprites[sprite['image']][int(spriteHeight)]

    for x in range(int(spriteHeight)):
        columnX = x + spriteScreenX-displaySprite.get_width()/2

        if columnX > screenWidth or columnX < 0:
            continue
        if depthList[int(columnX)] < distance:
            continue
        spriteRect = pygame.Rect(x * textureResolutionScale, 0, 1, displaySprite.get_height())
        
        screen.blit(displaySprite, (columnX, spriteScreenY-displaySprite.get_height()/2 + verticalOffset), spriteRect)




if __name__ == "__main__":

    import pygame
    import pygame.locals

    pygame.init()
    font = pygame.font.Font('freesansbold.ttf', 16)

    screen = pygame.Surface((screenWidth, screenHeight))
    displayScreen = pygame.display.set_mode((displayWidth, displayHeight))
    clock = pygame.time.Clock()

    floorRect = pygame.Rect(0, screenHeight//2, screenWidth, screenHeight//2)
    ceilingRect = pygame.Rect(0, 0, screenWidth, screenHeight//2)

    path = 'sprites\wall.png'
    wallTexture = pygame.image.load(path)
    wallTexture = pygame.transform.scale(wallTexture, (map.gridSize * textureResolutionScale, map.gridSize * textureResolutionScale)).convert()

    smile = pygame.image.load('sprites\sprite.png').convert_alpha()

    preScaledTextures = {}

    totalLoaded = 0

    def preRenderTextures():
        global totalLoaded

        for i in range(map.strongestLight):
            preScaledTextures[i+1] = {}
    
        # strongest light is when the wall will be at full brightness
        for l in range(map.strongestLight):
            
            for i in range(screenHeight+1):
                totalLoaded += 1
                
                scaledTexture = pygame.transform.scale(wallTexture, (wallTexture.get_width(), (i))).convert()
                darkTexture = scaledTexture.copy()
                darken(darkTexture, 1-(l/(map.strongestLight)))

                preScaledTextures[map.strongestLight-l][i] = darkTexture

    textureRenderThread = threading.Thread(target=preRenderTextures)
    textureRenderThread.start()

    while textureRenderThread.is_alive():

        clock.tick(30)

        displayScreen.fill(backgroundColour)
        assetText = Text(0, 0, f"Preloading Textures {totalLoaded}/{map.strongestLight*(screenHeight+1)}")
        displayScreen.blit(assetText.surface, (assetText.x, assetText.y))
        pygame.display.flip()



    sprites = []

    sprites.append({"image": smile, "x": 300, "y": 220, "distance":math.sqrt((300-player.posX)**2 + (220-player.posY)**2)})
    
    # for i in range(100):
    #     x = randint(65, 256)
    #     y = randint(65, 256)
    #     distance = math.sqrt((x-player.posX)**2 + (y-player.posY)**2)
    #     sprites.append({"image": smile, "x": x, "y": y, "distance": distance})

    sprites = sorted(sprites, key=lambda d: d['distance'], reverse=True)

    preRenderedSprites = {}
    
    totalLoaded = 0

    def preRenderSprites():
        global totalLoaded
        for i in range(len(sprites)):
            if sprites[i]['image'] in preRenderedSprites:
                totalLoaded += 1
                continue

            preRenderedSprites[sprites[i]['image']] = {}
            for j in range(1, screenHeight+1):
                totalLoaded += 1
        
                scaledTexture = pygame.transform.scale(sprites[i]['image'], (j, j)).convert_alpha()
                
                preRenderedSprites[sprites[i]['image']][j] = scaledTexture


    spriteRenderThread = threading.Thread(target=preRenderSprites)
    spriteRenderThread.start()

    
    while spriteRenderThread.is_alive():

        clock.tick(30)

        screen.fill(backgroundColour)
        assetText = Text(0, 0, f"Preloading Sprites {totalLoaded}/{len(sprites)*(screenHeight)}")
        screen.blit(assetText.surface, (assetText.x, assetText.y))
        scaledScreen = pygame.transform.scale(screen, (displayWidth, displayHeight), displayScreen)
        displayScreen.blit(scaledScreen, (0,0))
        pygame.display.flip()





    event = pygame.event

    while True:
        dt = clock.tick() / 1000
        pygame.display.set_caption(str(clock.get_fps()))
        screen.fill(backgroundColour)
        screen.fill(floorColour, floorRect)
        screen.fill(ceilingColour, ceilingRect)
        # drawMap()
        # player.drawPlayer(screen)
        # player.drawAngle(screen)


        keys=pygame.key.get_pressed()
        
        if keys[pygame.locals.K_w]:
            xVector, yVector = player.getVectors()
            dx = player.speed * xVector * dt
            dy = player.speed * yVector * dt
            gridPosX, gridPosY = map.getGridPos(player.posX, player.posY)
            gridPosNewX, gridPosNewY = map.getGridPos(player.posX+dx, player.posY+dy)
            if not map.isWall(gridPosNewX, gridPosY):
                player.posX += dx
            if not map.isWall(gridPosX, gridPosNewY):
                player.posY += dy


        if keys[pygame.locals.K_s]:
            xVector, yVector = player.getVectors()
            dx = -player.speed * xVector * dt
            dy = -player.speed * yVector * dt
            gridPosX, gridPosY = map.getGridPos(player.posX, player.posY)
            gridPosNewX, gridPosNewY = map.getGridPos(player.posX+dx, player.posY+dy)
            if not map.isWall(gridPosNewX, gridPosY):
                player.posX += dx
            if not map.isWall(gridPosX, gridPosNewY):
                player.posY += dy


        if keys[pygame.locals.K_a]:
            player.angle -= 180 * dt
            
            if player.angle < 0:
                player.angle = 360
            
            #player.angle = int(player.angle)

        if keys[pygame.locals.K_d]:
            player.angle += 180 * dt
            
            if player.angle > 360:
                player.angle = 0

        if keys[pygame.locals.K_i]:
            verticalOffset += 400 * dt
            verticalOffset = min(verticalOffset, halfScreenHeight)
            floorRect = pygame.Rect(0, screenHeight//2 + verticalOffset, screenWidth, screenHeight//2 - verticalOffset)
            ceilingRect = pygame.Rect(0, 0, screenWidth, screenHeight//2 + verticalOffset)

        if keys[pygame.locals.K_k]:
            verticalOffset -= 400 * dt
            verticalOffset = max(verticalOffset, -halfScreenHeight)
            floorRect = pygame.Rect(0, screenHeight//2 + verticalOffset, screenWidth, screenHeight//2 - verticalOffset)
            ceilingRect = pygame.Rect(0, 0, screenWidth, screenHeight//2 + verticalOffset)

        if keys[pygame.locals.K_f]:
            verticalOffset = 0
            floorRect = pygame.Rect(0, screenHeight//2 + verticalOffset, screenWidth, screenHeight//2)
            ceilingRect = pygame.Rect(0, 0, screenWidth, screenHeight//2)

        if keys[pygame.locals.K_e]:
            player.posY += player.speed//2 * dt
        
        if keys[pygame.locals.K_q]:
            player.posY -= player.speed//2 * dt
            
            

        depthList = []
        for i in range(-halfScreenWidth, halfScreenWidth):

            rayAngle = player.angle+i*angleStep
            ray = Ray(player.posX, player.posY, rayAngle)
            
            distance, offset, wallValue = ray.fireRay() 

            distance *= math.cos(math.radians(player.angle-rayAngle))

            depthList.append(distance)

            texture = wallTexture

            drawWall(i + halfScreenWidth, distance, offset, texture, wallValue)

        #### sort sprites by distancce, then draw furthert first
        
        sprites = sorted(sprites, key=lambda d: d['distance'], reverse=True)
        
        for sprite in sprites:
            drawSprite(sprite)

        for e in event.get():

            if e.type == pygame.QUIT:
                exit()

        scaledScreen = pygame.transform.scale(screen, (displayWidth, displayHeight), displayScreen)
        displayScreen.blit(scaledScreen, (0,0))

        pygame.display.flip()