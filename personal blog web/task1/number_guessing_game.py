#number guessing game

import random
number= random.randint(1,66)
guess = None
attempts =0
print("welcome to the number guessing game!")
while True:
    guess = int(input("guess the number:"))
    attempts +=1
    if guess < number:
        print("ayyiooo! your guess is too low")
    elif guess > number:
        print("ayyiooo! your guess is too high")
    else:
        print(f"congratulations! you guessed the number in {attempts} attempts")
        break
    print("the secret number was:",number)
