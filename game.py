import cv2
import numpy as np
import os
import random
import time

# Create folders if they don't exist
folderEatable = 'Objects/eatable'
folderNonEatable = 'Objects/noneatable'
os.makedirs(folderEatable, exist_ok=True)
os.makedirs(folderNonEatable, exist_ok=True)

# Check if folders have images
listEatable = os.listdir(folderEatable) if os.path.exists(folderEatable) else []
listNonEatable = os.listdir(folderNonEatable) if os.path.exists(folderNonEatable) else []

# Create placeholder images if no images found
if not listEatable:
    for i in range(5):
        img = np.zeros((80, 80, 4), dtype=np.uint8)
        color = (random.randint(100, 255), random.randint(100, 255), random.randint(100, 255), 255)
        if i == 0:
            cv2.circle(img, (40, 40), 30, color, -1)
            cv2.circle(img, (40, 20), 5, (0, 255, 0), -1)
        elif i == 1:
            cv2.rectangle(img, (15, 25), (65, 55), color, -1)
            cv2.rectangle(img, (10, 20), (70, 25), (210, 180, 140), -1)
            cv2.rectangle(img, (10, 55), (70, 60), (150, 40, 40), -1)
        elif i == 2:
            pts = np.array([[40, 10], [10, 40], [40, 70]], np.int32)
            cv2.fillPoly(img, [pts], color)
            cv2.circle(img, (35, 30), 5, (255, 255, 0), -1)
            cv2.circle(img, (25, 45), 5, (255, 100, 100), -1)
        elif i == 3:
            cv2.circle(img, (40, 30), 25, color, -1)
            cv2.rectangle(img, (30, 30), (50, 70), (210, 180, 140), -1)
        else:
            cv2.circle(img, (40, 40), 30, (210, 180, 140), -1)
            cv2.circle(img, (40, 40), 15, color, -1)
        cv2.imwrite(f'Objects/eatable/food{i}.png', img)
    listEatable = os.listdir(folderEatable) if os.path.exists(folderEatable) else []

if not listNonEatable:
    for i in range(3):
        img = np.zeros((80, 80, 4), dtype=np.uint8)
        color = (random.randint(0, 100), random.randint(0, 100), random.randint(100, 255), 255)
        if i == 0:
            cv2.circle(img, (40, 30), 20, color, -1)
            cv2.rectangle(img, (20, 30), (60, 50), color, -1)
            cv2.circle(img, (30, 20), 5, (0, 0, 0), -1)
            cv2.circle(img, (50, 20), 5, (0, 0, 0), -1)
            cv2.rectangle(img, (30, 40), (50, 45), (0, 0, 0), -1)
        elif i == 1:
            cv2.circle(img, (40, 40), 25, color, -1)
            cv2.rectangle(img, (35, 15), (45, 25), (100, 100, 100), -1)
            cv2.circle(img, (40, 15), 5, (255, 0, 0), -1)
        else:
            cv2.rectangle(img, (25, 20), (55, 60), color, -1)
            cv2.rectangle(img, (30, 25), (50, 30), (0, 0, 0), -1)
            cv2.putText(img, "!", (38, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        cv2.imwrite(f'Objects/noneatable/poison{i}.png', img)
    listNonEatable = os.listdir(folderNonEatable)

eatables = [cv2.imread(f'{folderEatable}/{object}', cv2.IMREAD_UNCHANGED) for object in listEatable]
Noneatables = [cv2.imread(f'{folderNonEatable}/{object}', cv2.IMREAD_UNCHANGED) for object in listNonEatable]

def resize_image(image, target_size=(80, 80)):
    if image is not None and image.shape[0] > 0 and image.shape[1] > 0:
        return cv2.resize(image, target_size, interpolation=cv2.INTER_AREA)
    return image

eatables = [resize_image(img) for img in eatables]
Noneatables = [resize_image(img) for img in Noneatables]

# --- GAME PARAMETERS ---
current_speed = 0.5  # Initial speed (very slow)
level = 1
correct_catches_in_level = 0
non_eatable_caught = 0
max_non_eatable = 5  # Game ends after catching 5 non-eatables

class FallingObject:
    def __init__(self):
        self.reset()
        
    def reset(self):
        self.pos = [random.randint(100, 1000), random.randint(-300, -100)]
        # Very slow base speed - perfect for young children
        self.speed = random.uniform(0.5, 1.0) * current_speed
        if random.random() < 0.7:
            self.object = eatables[random.randint(0, len(eatables)-1)]
            self.isEatable = True
        else:
            self.object = Noneatables[random.randint(0, len(Noneatables)-1)]
            self.isEatable = False
        if self.object is not None:
            self.object = resize_image(self.object)
        self.radius = min(self.object.shape[0], self.object.shape[1]) // 2 if self.object is not None else 0


falling_objects = [FallingObject() for _ in range(3)]
count = 0
missed_eatable = 0
gameOver = False
mouth_open = False
mouth_x, mouth_y = 640, 360
effect_text = ""
effect_timer = 0
effect_color = (0, 0, 0)
show_rules = True
level_up_message = ""
level_up_timer = 0

# --- BACKGROUND AND MONSTER ---
def create_arcade_background():
    bg = np.zeros((720, 1280, 3), dtype=np.uint8)
    for i in range(0, 1280, 40):
        cv2.line(bg, (i, 0), (i, 720), (50, 50, 100), 1)
    for i in range(0, 720, 40):
        cv2.line(bg, (0, i), (1280, i), (50, 50, 100), 1)
    for _ in range(50):
        x, y = random.randint(0, 1279), random.randint(0, 719)
        size = random.randint(1, 3)
        color = (random.randint(100, 255), random.randint(100, 255), random.randint(100, 255))
        cv2.circle(bg, (x, y), size, color, -1)
    return bg

arcade_bg = create_arcade_background()

def create_monster(open_mouth=False):
    monster = np.zeros((120, 120, 4), dtype=np.uint8)
    cv2.circle(monster, (60, 60), 50, (0, 200, 0), -1)
    cv2.circle(monster, (60, 60), 50, (0, 100, 0), 3)
    cv2.circle(monster, (40, 40), 10, (255, 255, 255), -1)
    cv2.circle(monster, (80, 40), 10, (255, 255, 255), -1)
    cv2.circle(monster, (40, 40), 5, (0, 0, 0), -1)
    cv2.circle(monster, (80, 40), 5, (0, 0, 0), -1)
    if open_mouth:
        cv2.ellipse(monster, (60, 80), (25, 15), 0, 0, 180, (0, 0, 0), -1)
    else:
        cv2.ellipse(monster, (60, 80), (20, 10), 0, 0, 180, (0, 0, 0), 3)
    return monster

monster_closed = create_monster(False)
monster_open = create_monster(True)

def overlayPNG(background, overlay, pos):
    x, y = int(pos[0]), int(pos[1])
    if overlay is None:
        return background
    h, w = overlay.shape[:2]
    if y < 0 or y + h > background.shape[0] or x < 0 or x + w > background.shape[1]:
        return background
    alpha = overlay[:, :, 3] / 255.0 if overlay.shape[2] == 4 else np.ones((h, w))
    for c in range(3):
        background[y:y+h, x:x+w, c] = (alpha * overlay[:, :, c] + (1 - alpha) * background[y:y+h, x:x+w, c])
    return background

def findDistance(p1, p2):
    return np.sqrt((p1[0]-p2[0])**2 + (p1[1]-p2[1])**2)

def show_effect(message, color):
    global effect_text, effect_timer, effect_color
    effect_text = message
    effect_timer = 30
    effect_color = color

def show_level_up(message):
    global level_up_message, level_up_timer
    level_up_message = message
    level_up_timer = 60  # Show for 2 seconds at 30fps

def get_center_x(text, font_scale, thickness):
    size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)[0]
    return (1280 - size[0]) // 2

def draw_text_with_bg(img, text, pos, font_scale, color, thickness, bg_color=(0,0,0)):
    size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)[0]
    x, y = pos
    cv2.rectangle(img, (x, y-size[1]-5), (x+size[0], y+5), bg_color, -1)
    cv2.putText(img, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, font_scale, color, thickness)
    return size

def mouse_event(event, x, y, flags, param):
    global mouth_x, mouth_y
    if event == cv2.EVENT_MOUSEMOVE:
        mouth_x, mouth_y = x, y

cv2.namedWindow("Hungry Monster Game", cv2.WINDOW_NORMAL)
cv2.setMouseCallback("Hungry Monster Game", mouse_event)

# --- GAME LOOP ---
mouth_open_duration = 0
mouth_open_max_duration = 20
MOUTH_RADIUS = 70
space_pressed = False
space_just_pressed = False

while True:
    img = cv2.addWeighted(np.zeros((720,1280,3),np.uint8),0.2,arcade_bg,0.8,0)
    
    if show_rules:
        overlay = cv2.addWeighted(img,0.7,np.zeros((720,1280,3),np.uint8),0.3,0)
        title = "HUNGRY MONSTER GAME"
        draw_text_with_bg(overlay, title, (get_center_x(title,2,4),200),2,(255,215,0),4,(0,0,0))
        rules = ["Catch food, avoid poison!","Miss 5 food: GAME OVER","MOUSE: Move monster","SPACE: Open mouth","Q: Quit | R: Restart"]
        for i, rule in enumerate(rules):
            draw_text_with_bg(overlay, rule, (get_center_x(rule,1,2), 300+i*50),1,(200,200,255),2,(0,0,0))
        start_text = "Press any key to START"
        draw_text_with_bg(overlay,start_text,(get_center_x(start_text,1,2),500),1,(0,255,0),2,(0,0,0))
        img = overlay
        key = cv2.waitKey(1) & 0xFF
        if key != 255:
            show_rules = False
            show_level_up(f"LEVEL {level}")  # Show initial level
        cv2.imshow("Hungry Monster Game", img)
        continue
    
    key = cv2.waitKey(1) & 0xFF
    
    # SPACE handling
    space_just_pressed = False
    if key == ord(' '):
        if not space_pressed:
            space_just_pressed = True
            space_pressed = True
            mouth_open = True
            mouth_open_duration = mouth_open_max_duration
    else:
        space_pressed = False
    
    if not gameOver:
        for obj in falling_objects:
            if obj.object is None: continue
            img = overlayPNG(img, obj.object, obj.pos)
            # Very slow falling speed - perfect for young children
            obj.pos[1] += obj.speed
            
            if obj.pos[1] > 720:
                if obj.isEatable:
                    missed_eatable += 1
                    if missed_eatable>=5:
                        gameOver=True
                        show_effect("TOO MANY MISSED! GAME OVER",(0,0,255))
                obj.reset()
                obj.speed = random.uniform(0.5, 1.0) * current_speed
                continue
            
            obj_center = [int(obj.pos[0]+obj.object.shape[1]/2), int(obj.pos[1]+obj.object.shape[0]/2)]
            if findDistance((mouth_x,mouth_y), obj_center)<(MOUTH_RADIUS+obj.radius) and mouth_open:
                if obj.isEatable:
                    count+=1
                    correct_catches_in_level += 1
                    
                    # Level progression: after 6 correct catches, level up
                    if correct_catches_in_level >= 6:
                        level += 1
                        correct_catches_in_level = 0
                        # Increase speed by 20% each level (small, gradual increase)
                        current_speed *= 1.20
                        show_level_up(f"LEVEL {level}")
                        # Update all objects with new speed
                        for falling_obj in falling_objects:
                            falling_obj.speed = random.uniform(0.5, 1.0) * current_speed
                    
                    show_effect("YUM! +1",(0,255,100))
                    obj.reset()
                    obj.speed = random.uniform(0.5, 1.0) * current_speed
                else:
                    non_eatable_caught += 1
                    if non_eatable_caught >= max_non_eatable:
                        gameOver = True
                        show_effect("OUCH! TOO MUCH POISON! GAME OVER",(0,0,255))
                    else:
                        show_effect(f"POISONED! {max_non_eatable - non_eatable_caught} left",(255,0,0))
                    obj.reset()
                    obj.speed = random.uniform(0.5, 1.0) * current_speed
        
        monster_img = monster_open if mouth_open else monster_closed
        img = overlayPNG(img, monster_img, (mouth_x-60, mouth_y-60))
        cv2.circle(img, (mouth_x, mouth_y), MOUTH_RADIUS, (0,255,0) if mouth_open else (255,255,0), 3 if mouth_open else 2)
        
        if effect_timer>0:
            draw_text_with_bg(img,effect_text,(get_center_x(effect_text,1.8,4),150),1.8,effect_color,4)
            effect_timer-=1
            
        # Show level up message
        if level_up_timer > 0:
            draw_text_with_bg(img, level_up_message, (get_center_x(level_up_message, 2, 4), 200), 2, (0, 255, 255), 4)
            level_up_timer -= 1
        
        draw_text_with_bg(img,f"STATUS: {'EATING!' if mouth_open else 'READY TO EAT'}",(50,50),1.2,(0,255,0) if mouth_open else (100,100,255),3)
        draw_text_with_bg(img,f"SCORE: {count}",(1280-250,50),1.5,(255,215,0),4)
        draw_text_with_bg(img,f"MISSED: {missed_eatable}/5",(1280-250,90),1.0,(200,100,100),2)
        draw_text_with_bg(img,f"LEVEL: {level}",(1280-250,130),1.2,(0,200,255),3)
        draw_text_with_bg(img,f"POISON: {non_eatable_caught}/{max_non_eatable}",(1280-250,170),1.0,(255,100,100),2)
        draw_text_with_bg(img,"SPACE to open mouth | MOUSE to move",(get_center_x("SPACE to open mouth | MOUSE to move",0.7,2),680),0.7,(200,200,255),2)
        draw_text_with_bg(img,"Q to QUIT | R to RESTART",(get_center_x("Q to QUIT | R to RESTART",0.7,2),710),0.7,(200,200,255),2)
    
    else:
        overlay = cv2.addWeighted(img,0.7,np.zeros((720,1280,3),np.uint8),0.3,0)
        draw_text_with_bg(overlay,"GAME OVER",(get_center_x("GAME OVER",2,4),300),2,(0,0,255),4,(0,0,0))
        draw_text_with_bg(overlay,f"FINAL SCORE: {count}",(get_center_x(f"FINAL SCORE: {count}",1.5,3),350),1.5,(255,215,0),3,(0,0,0))
        draw_text_with_bg(overlay,f"MISSED FOOD: {missed_eatable}",(get_center_x(f"MISSED FOOD: {missed_eatable}",1.0,2),390),1.0,(200,100,100),2,(0,0,0))
        draw_text_with_bg(overlay,f"POISON CAUGHT: {non_eatable_caught}",(get_center_x(f"POISON CAUGHT: {non_eatable_caught}",1.0,2),420),1.0,(255,100,100),2,(0,0,0))
        draw_text_with_bg(overlay,f"FINAL LEVEL: {level}",(get_center_x(f"FINAL LEVEL: {level}",1.0,2),450),1.0,(0,200,255),2,(0,0,0))
        draw_text_with_bg(overlay,"Press R to RESTART",(get_center_x("Press R to RESTART",0.8,2),480),0.8,(200,200,200),2,(0,0,0))
        draw_text_with_bg(overlay,"Press Q to QUIT",(get_center_x("Press Q to QUIT",0.8,2),510),0.8,(200,200,200),2,(0,0,0))
        img = overlay

    cv2.imshow("Hungry Monster Game", img)
    
    if mouth_open_duration>0:
        mouth_open_duration-=1
    else:
        mouth_open=False
    
    if key == ord('r'):
        falling_objects = [FallingObject() for _ in range(3)]
        count=0
        missed_eatable=0
        gameOver=False
        effect_text=""
        show_rules=True
        current_speed=0.5  # Reset to initial slow speed
        level=1
        correct_catches_in_level = 0
        non_eatable_caught = 0
        mouth_open=False
        mouth_open_duration=0
    elif key == ord('q'):
        break

cv2.destroyAllWindows()
