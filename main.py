# Two Player Battle (micro:bit radio) - 同 main.ts 同步, 邏輯一致
# sprite = 自己受咗幾多 damage (0 = full HP, 110 = 剩一滴血, >110 = game over)
# Radio protocol:
#   0 / 1   = normal hit (0 係舊版相容), 對方 +10 damage
#   "ult"   = shake ult, 對方 +50 damage
#   101     = ack: normal hit 有效命中 -> 攻擊方 +1 score
#   102     = ack: ult 有效命中 -> 攻擊方 +5 score
#   103     = ack: kill -> 攻擊方 +10 score
# Score 只喺收到 ack (即對方真係食咗 hit/kill) 先加, 㩒掣本身唔加分, 防 farm。
sprite = 0
dead = False
last_ult_time = -10000

def on_received_number(receivedNumber):
    global sprite, dead
    if receivedNumber == 101:
        game.add_score(1)
    elif receivedNumber == 102:
        game.add_score(5)
    elif receivedNumber == 103:
        game.add_score(10)
    elif (receivedNumber == 0 or receivedNumber == 1) and not dead:
        sprite += 10
        if sprite > 110:
            dead = True
            radio.send_number(103)
            game.game_over()
        else:
            radio.send_number(101)
radio.on_received_number(on_received_number)

def on_received_string(receivedString):
    global sprite, dead
    if (receivedString == "ult" or receivedString == "") and not dead:
        sprite += 50
        if sprite > 110:
            dead = True
            radio.send_number(103)
            game.game_over()
        else:
            radio.send_number(102)
radio.on_received_string(on_received_string)

def on_button_pressed_a():
    if not dead:
        radio.send_number(1)
input.on_button_pressed(Button.A, on_button_pressed_a)

def on_button_pressed_b():
    # Heal: damage -10, clamp 喺 0..110, 唔會 heal 到負數/過 max, 死咗唔可以翻生
    global sprite
    if not dead:
        sprite = sprite - 10
        if sprite < 0:
            sprite = 0
        if sprite > 110:
            sprite = 110
input.on_button_pressed(Button.B, on_button_pressed_b)

def on_gesture_shake():
    # Ult: damage >= 90 先用到, 10 秒 cooldown 防 spam
    global last_ult_time
    if not dead and sprite >= 90 and input.running_time() - last_ult_time >= 10000:
        last_ult_time = input.running_time()
        radio.send_string("ult")
input.on_gesture(Gesture.SHAKE, on_gesture_shake)

led.set_brightness(255)
radio.set_group(255)
sprite = 0
dead = False
game.set_score(0)
basic.show_leds("""
    . . . . .
    . . . . .
    . . . . .
    . . . . .
    . . . . .
    """)

def on_forever():
    # 由高至低 check, 110 pattern 先至 reachable; 用 >= 唔用 ==, 非 10 倍數都顯示到
    if sprite >= 110:
        basic.show_leds("""
            # # # # #
            # # # # #
            # # . # #
            # # # # #
            # # # # #
            """)
    elif sprite >= 100:
        basic.show_leds("""
            . # # # #
            # # # # #
            # # . # #
            # # # # #
            # # # # .
            """)
    elif sprite >= 90:
        basic.show_leds("""
            . # # # #
            . # # # #
            # # . # #
            # # # # .
            # # # # .
            """)
    elif sprite >= 80:
        basic.show_leds("""
            . # # # #
            . # # # #
            . # . # .
            # # # # .
            # # # # .
            """)
    elif sprite >= 70:
        basic.show_leds("""
            . # # # #
            . # # # .
            . # . # .
            . # # # .
            # # # # .
            """)
    elif sprite >= 60:
        basic.show_leds("""
            . # # # .
            . # # # .
            . # . # .
            . # # # .
            . # # # .
            """)
    elif sprite >= 50:
        basic.show_leds("""
            . # # . .
            . # # # .
            . # . # .
            . # # # .
            . . # # .
            """)
    elif sprite >= 40:
        basic.show_leds("""
            . # . . .
            . # # # .
            . # . # .
            . # # # .
            . . . # .
            """)
    elif sprite >= 30:
        basic.show_leds("""
            . . . . .
            . # # # .
            . # . # .
            . # # # .
            . . . . .
            """)
    elif sprite >= 20:
        basic.show_leds("""
            . . . . .
            . . # . .
            . # . # .
            . . # . .
            . . . . .
            """)
    elif sprite >= 10:
        basic.show_leds("""
            . . . . .
            . . . . .
            . . # . .
            . . . . .
            . . . . .
            """)
    else:
        basic.show_leds("""
            . . . . .
            . . . . .
            . . . . .
            . . . . .
            . . . . .
            """)
basic.forever(on_forever)
