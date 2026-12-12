// Two Player Battle (micro:bit radio)
// sprite = 自己受咗幾多 damage (0 = full HP, 110 = 剩一滴血, >110 = game over)
// Radio protocol:
//   0 / 1   = normal hit (0 係舊版相容), 對方 +10 damage
//   "ult"   = shake ult, 對方 +50 damage
//   101     = ack: normal hit 有效命中 -> 攻擊方 +1 score
//   102     = ack: ult 有效命中 -> 攻擊方 +5 score
//   103     = ack: kill -> 攻擊方 +10 score
// Score 只喺收到 ack (即對方真係食咗 hit/kill) 先加, 㩒掣本身唔加分, 防 farm。
let sprite = 0
let dead = false
let lastUltTime = -10000

radio.onReceivedNumber(function (receivedNumber) {
    if (receivedNumber == 101) {
        game.addScore(1)
    } else if (receivedNumber == 102) {
        game.addScore(5)
    } else if (receivedNumber == 103) {
        game.addScore(10)
    } else if ((receivedNumber == 0 || receivedNumber == 1) && !dead) {
        sprite += 10
        if (sprite > 110) {
            dead = true
            radio.sendNumber(103)
            game.gameOver()
        } else {
            radio.sendNumber(101)
        }
    }
})
radio.onReceivedString(function (receivedString) {
    if ((receivedString == "ult" || receivedString == "") && !dead) {
        sprite += 50
        if (sprite > 110) {
            dead = true
            radio.sendNumber(103)
            game.gameOver()
        } else {
            radio.sendNumber(102)
        }
    }
})
input.onButtonPressed(Button.A, function () {
    if (!dead) {
        radio.sendNumber(1)
    }
})
input.onButtonPressed(Button.B, function () {
    // Heal: damage -10, clamp 喺 0..110, 唔會 heal 到負數/過 max, 死咗唔可以翻生
    if (!dead) {
        sprite = sprite - 10
        if (sprite < 0) {
            sprite = 0
        }
        if (sprite > 110) {
            sprite = 110
        }
    }
})
input.onGesture(Gesture.Shake, function () {
    // Ult: damage >= 90 先用到, 10 秒 cooldown 防 spam
    if (!dead && sprite >= 90 && input.runningTime() - lastUltTime >= 10000) {
        lastUltTime = input.runningTime()
        radio.sendString("ult")
    }
})

led.setBrightness(255)
radio.setGroup(255)
sprite = 0
dead = false
game.setScore(0)
basic.showLeds(`
    . . . . .
    . . . . .
    . . . . .
    . . . . .
    . . . . .
    `)
basic.forever(function () {
    // 由高至低 check, 110 pattern 先至 reachable; 用 >= 唔用 ==, 非 10 倍數都顯示到
    if (sprite >= 110) {
        basic.showLeds(`
            # # # # #
            # # # # #
            # # . # #
            # # # # #
            # # # # #
            `)
    } else if (sprite >= 100) {
        basic.showLeds(`
            . # # # #
            # # # # #
            # # . # #
            # # # # #
            # # # # .
            `)
    } else if (sprite >= 90) {
        basic.showLeds(`
            . # # # #
            . # # # #
            # # . # #
            # # # # .
            # # # # .
            `)
    } else if (sprite >= 80) {
        basic.showLeds(`
            . # # # #
            . # # # #
            . # . # .
            # # # # .
            # # # # .
            `)
    } else if (sprite >= 70) {
        basic.showLeds(`
            . # # # #
            . # # # .
            . # . # .
            . # # # .
            # # # # .
            `)
    } else if (sprite >= 60) {
        basic.showLeds(`
            . # # # .
            . # # # .
            . # . # .
            . # # # .
            . # # # .
            `)
    } else if (sprite >= 50) {
        basic.showLeds(`
            . # # . .
            . # # # .
            . # . # .
            . # # # .
            . . # # .
            `)
    } else if (sprite >= 40) {
        basic.showLeds(`
            . # . . .
            . # # # .
            . # . # .
            . # # # .
            . . . # .
            `)
    } else if (sprite >= 30) {
        basic.showLeds(`
            . . . . .
            . # # # .
            . # . # .
            . # # # .
            . . . . .
            `)
    } else if (sprite >= 20) {
        basic.showLeds(`
            . . . . .
            . . # . .
            . # . # .
            . . # . .
            . . . . .
            `)
    } else if (sprite >= 10) {
        basic.showLeds(`
            . . . . .
            . . . . .
            . . # . .
            . . . . .
            . . . . .
            `)
    } else {
        basic.showLeds(`
            . . . . .
            . . . . .
            . . . . .
            . . . . .
            . . . . .
            `)
    }
})
