
import turtle




snowflake = turtle.Turtle()
snowflake.speed(0)  
snowflake.pensize(6)

def draw_branch():
    i = 0
    while i < 3:
        snowflake.forward(30)
        snowflake.right(45)
        snowflake.forward(15)
        snowflake.backward(15)
        snowflake.left(90)
        snowflake.forward(15)
        snowflake.backward(15)
        snowflake.right(45)
        i += 1

    snowflake.backward(90)


for _ in range(8):
    draw_branch()
    snowflake.right(360 / 8)  


snowflake.hideturtle()
turtle.done()