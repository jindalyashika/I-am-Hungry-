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
    # Create simple food shapes
    for i in range(5):
        img = np.zeros((80, 80, 4), dtype=np.uint8)
        color = (random.randint(100, 255), random.randint(100, 255), random.randint(100, 255), 255)
        if i == 0:  # Apple
            cv2.circle(img, (40, 40), 30, color, -1)
            cv2.circle(img, (40, 20), 5, (0, 255, 0), -1)
        elif i == 1:  # Burger
            cv2.rectangle(img, (15, 25), (65, 55), color, -1)
            cv2.rectangle(img, (10, 20), (70, 25), (210, 180, 140), -1)
            cv2.rectangle(img, (10, 55), (70, 60), (150, 40, 40), -1)
        elif i == 2:  # Pizza slice
            pts = np.array([[40, 10], [10, 40], [40, 70]], np.int32)
            cv2.fillPoly(img, [pts], color)
            cv2.circle(img, (35, 30), 5, (255, 255, 0), -1)
            cv2.circle(img, (25, 45), 5, (255, 100, 100), -1)
        elif i == 3:  # Ice cream
            cv2.circle(img, (40, 30), 25, color, -1)
            cv2.rectangle(img, (30, 30), (50, 70), (210, 180, 140), -1)
        else:  # Donut
            cv2.circle(img, (40, 40), 30, (210, 180, 140), -1)
            cv2.circle(img, (40, 40), 15, color, -1)
        
        cv2.imwrite(f'Objects/eatable/food{i}.png', img)
    listEatable = os.listdir(folderEatable)

if not listNonEatable:
    # Create simple poison shapes
    for i in range(3):
        img = np.zeros((80, 80, 4), dtype=np.uint8)
        color = (random.randint(0, 100), random.randint(0, 100), random.randint(100, 255), 255)
        if i == 0:  # Skull
            cv2.circle(img, (40, 30), 20, color, -1)
            cv2.rectangle(img, (20, 30), (60, 50), color, -1)
            cv2.circle(img, (30, 20), 5, (0, 0, 0), -1)
            cv2.circle(img, (50, 20), 5, (0, 0, 0), -1)
            cv2.rectangle(img, (30, 40), (50, 45), (0, 0, 0), -1)
        elif i == 1:  # Bomb
            cv2.circle(img, (40, 40), 25, color, -1)
            cv2.rectangle(img, (35, 15), (45, 25), (100, 100, 100), -1)
            cv2.circle(img, (40, 15), 5, (255, 0, 0), -1)
        else:  # Poison bottle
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

class FallingObject:
    def __init__(self):
        self.reset()
        
    def reset(self):
        self.pos = [random.randint(100, 1000), random.randint(-300, -100)]
        self.speed = random.uniform(3.0, 6.0)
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
game_speed = 1.5

# Create fun arcade-style background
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

# Create monster image
def create_monster():
    monster = np.zeros((120, 120, 4), dtype=np.uint8)
    cv2.circle(monster, (60, 60), 50, (0, 200, 0), -1)
    cv2.circle(monster, (60, 60), 50, (0, 100, 0), 3)
    cv2.circle(monster, (40, 40), 10, (255, 255, 255), -1)
    cv2.circle(monster, (80, 40), 10, (255, 255, 255), -1)
    cv2.circle(monster, (40, 40), 5, (0, 0, 0), -1)
    cv2.circle(monster, (80, 40), 5, (0, 0, 0), -1)
    cv2.ellipse(monster, (60, 80), (20, 10), 0, 0, 180, (0, 0, 0), 3)
    return monster

def create_monster_open():
    monster = np.zeros((120, 120, 4), dtype=np.uint8)
    cv2.circle(monster, (60, 60), 50, (0, 200, 0), -1)
    cv2.circle(monster, (60, 60), 50, (0, 100, 0), 3)
    cv2.circle(monster, (40, 40), 10, (255, 255, 255), -1)
    cv2.circle(monster, (80, 40), 10, (255, 255, 255), -1)
    cv2.circle(monster, (40, 40), 5, (0, 0, 0), -1)
    cv2.circle(monster, (80, 40), 5, (0, 0, 0), -1)
    cv2.ellipse(monster, (60, 80), (25, 15), 0, 0, 180, (0, 0, 0), -1)
    return monster

monster_closed = create_monster()
monster_open = create_monster_open()

def overlayPNG(background, overlay, pos):
    x, y = pos
    x, y = int(x), int(y)
    if overlay is None:
        return background
    h, w = overlay.shape[:2]
    if y < 0 or y + h > background.shape[0] or x < 0 or x + w > background.shape[1]:
        return background
    if overlay.shape[2] == 4:
        alpha = overlay[:, :, 3] / 255.0
    else:
        alpha = np.ones((h, w))
    for c in range(0, 3):
        if background[y:y+h, x:x+w, c].shape == (alpha * overlay[:, :, c]).shape:
            background[y:y+h, x:x+w, c] = (
                alpha * overlay[:, :, c] + 
                (1 - alpha) * background[y:y+h, x:x+w, c]
            )
    return background

def findDistance(point1, point2):
    return np.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)

def show_effect(message, color):
    global effect_text, effect_timer, effect_color
    effect_text = message
    effect_timer = 30
    effect_color = color

def get_center_x(text, font_scale, thickness):
    text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)[0]
    return (1280 - text_size[0]) // 2

def draw_text_with_bg(img, text, pos, font_scale, color, thickness, bg_color=(0, 0, 0)):
    text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)[0]
    x, y = pos
    cv2.rectangle(img, (x, y - text_size[1] - 5), (x + text_size[0], y + 5), bg_color, -1)
    cv2.putText(img, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, font_scale, color, thickness)
    return text_size

def mouse_event(event, x, y, flags, param):
    global mouth_x, mouth_y
    if event == cv2.EVENT_MOUSEMOVE:
        mouth_x, mouth_y = x, y

cv2.namedWindow("Hungry Monster Game", cv2.WINDOW_NORMAL)
cv2.setMouseCallback("Hungry Monster Game", mouse_event)

prev_time = time.time()
fps = 30
mouth_open_duration = 0
mouth_open_max_duration = 15
MOUTH_RADIUS = 60

# SIMPLE space bar handling
space_pressed = False

while True:
    current_time = time.time()
    
    img = np.zeros((720, 1280, 3), dtype=np.uint8)
    img = cv2.addWeighted(img, 0.2, arcade_bg, 0.8, 0)
    
    if show_rules:
        overlay = np.zeros((720, 1280, 3), dtype=np.uint8)
        overlay = cv2.addWeighted(img, 0.7, overlay, 0.3, 0)
        title = "HUNGRY MONSTER GAME"
        title_x = get_center_x(title, 2, 4)
        draw_text_with_bg(overlay, title, (title_x, 200), 2, (255, 215, 0), 4, (0, 0, 0))
        rules = [
            "Catch food, avoid poison!",
            "Miss 5 food items: GAME OVER",
            "MOUSE: Move monster",
            "SPACE: Open mouth to eat",
            "Q: Quit | R to Restart"
        ]
        for i, rule in enumerate(rules):
            rule_x = get_center_x(rule, 1, 2)
            draw_text_with_bg(overlay, rule, (rule_x, 300 + i*50), 1, (200, 200, 255), 2, (0, 0, 0))
        start_text = "Press any key to START"
        start_x = get_center_x(start_text, 1, 2)
        draw_text_with_bg(overlay, start_text, (start_x, 500), 1, (0, 255, 0), 2, (0, 0, 0))
        img = overlay
        cv2.imshow("Hungry Monster Game", img)
        key = cv2.waitKey(1) & 0xFF
        if key != 255:
            show_rules = False
        continue
    
    # Check for key presses FIRST
    key = cv2.waitKey(1) & 0xFF
    
    if not gameOver:
        # Handle space bar press
        if key == ord(' '):
            space_pressed = True
            mouth_open = True
            mouth_open_duration = mouth_open_max_duration
        else:
            space_pressed = False
        
        # Update and draw all falling objects
        for obj in falling_objects:
            if obj.object is not None:
                display_pos = [int(obj.pos[0]), int(obj.pos[1])]
                img = overlayPNG(img, obj.object, display_pos)
                obj.pos[1] += obj.speed * game_speed
                
                if obj.pos[1] > 720:
                    if obj.isEatable:
                        missed_eatable += 1
                        if missed_eatable >= 5:
                            gameOver = True
                            show_effect("TOO MANY MISSED! GAME OVER", (0, 0, 255))
                    obj.reset()
                    continue

                obj_center_x = int(obj.pos[0] + obj.object.shape[1] // 2)
                obj_center_y = int(obj.pos[1] + obj.object.shape[0] // 2)
                disMouthObject = findDistance((mouth_x, mouth_y), (obj_center_x, obj_center_y))
                
                # Check collision when space is pressed
                if disMouthObject < (MOUTH_RADIUS + obj.radius) and space_pressed:
                    if obj.isEatable:
                        count += 1
                        if count % 5 == 0:
                            show_effect(f"GREAT! +{count}", (0, 255, 0))
                        cv2.circle(img, (obj_center_x, obj_center_y), 40, (0, 255, 0), -1)
                        obj.reset()
                    else:
                        gameOver = True
                        cv2.circle(img, (mouth_x, mouth_y), 50, (0, 0, 255), -1)
                        show_effect("OUCH! POISONED! GAME OVER", (0, 0, 255))
                        break

        # Draw monster
        monster_img = monster_open if mouth_open else monster_closed
        img = overlayPNG(img, monster_img, (mouth_x - 60, mouth_y - 60))
        cv2.circle(img, (mouth_x, mouth_y), MOUTH_RADIUS, (255, 255, 0), 2)

        if effect_timer > 0:
            text_x = get_center_x(effect_text, 1.8, 4)
            draw_text_with_bg(img, effect_text, (text_x, 200), 1.8, effect_color, 4)
            effect_timer -= 1

        mouth_status = "EATING!" if mouth_open else "HUNGRY"
        status_color = (0, 255, 0) if mouth_open else (100, 100, 255)
        draw_text_with_bg(img, f"STATUS: {mouth_status}", (50, 50), 1.2, status_color, 3)
        draw_text_with_bg(img, f"SCORE: {count}", (1280 - 250, 50), 1.5, (255, 215, 0), 4)
        draw_text_with_bg(img, f"MISSED: {missed_eatable}/5", (1280 - 250, 90), 1.0, (200, 100, 100), 2)
        controls_text = "SPACE to eat | MOUSE to move monster"
        controls_x = get_center_x(controls_text, 0.7, 2)
        draw_text_with_bg(img, controls_text, (controls_x, 680), 0.7, (200, 200, 255), 2)
        quit_text = "Q to QUIT | R to RESTART"
        quit_x = get_center_x(quit_text, 0.7, 2)
        draw_text_with_bg(img, quit_text, (quit_x, 710), 0.7, (200, 200, 255), 2)
        
    else:
        overlay = np.zeros((720, 1280, 3), dtype=np.uint8)
        overlay = cv2.addWeighted(img, 0.7, overlay, 0.3, 0)
        game_over_text = "GAME OVER"
        game_over_x = get_center_x(game_over_text, 2, 4)
        draw_text_with_bg(overlay, game_over_text, (game_over_x, 300), 2, (0, 0, 255), 4, (0, 0, 0))
        score_text = f"FINAL SCORE: {count}"
        score_x = get_center_x(score_text, 1.5, 3)
        draw_text_with_bg(overlay, score_text, (score_x, 350), 1.5, (255, 215, 0), 3, (0, 0, 0))
        missed_text = f"MISSED FOOD: {missed_eatable}"
        missed_x = get_center_x(missed_text, 1.0, 2)
        draw_text_with_bg(overlay, missed_text, (missed_x, 390), 1.0, (200, 100, 100), 2, (0, 0, 0))
        restart_text = "Press R to RESTART"
        restart_x = get_center_x(restart_text, 0.8, 2)
        draw_text_with_bg(overlay, restart_text, (restart_x, 430), 0.8, (200, 200, 200), 2, (0, 0, 0))
        quit_text = "Press Q to QUIT"
        quit_x = get_center_x(quit_text, 0.8, 2)
        draw_text_with_bg(overlay, quit_text, (quit_x, 460), 0.8, (200, 200, 200), 2, (0, 0, 0))
        img = overlay

    cv2.imshow("Hungry Monster Game", img)
    
    # Keep mouth open for duration
    if mouth_open_duration > 0:
        mouth_open_duration -= 1
    else:
        mouth_open = False
        
    # Handle other keys
    if key == ord('r'):
        falling_objects = [FallingObject() for _ in range(3)]
        count = 0
        missed_eatable = 0
        gameOver = False
        effect_text = ""
        show_rules = True
        game_speed = 1.5
    elif key == ord('q'):
        break
    elif key == ord('+') or key == ord('='):
        game_speed = min(3.0, game_speed + 0.2)
    elif key == ord('-') or key == ord('_'):
        game_speed = max(0.8, game_speed - 0.2)

    # Control frame rate
    wait_time = max(1, int(1000/fps - (time.time() - current_time) * 1000))
    if wait_time > 0:
        cv2.waitKey(wait_time)

cv2.destroyAllWindows()