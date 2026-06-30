'''to create an simple calcuator using python
to do the simple mathematical operations suach as;
multilication,addition ,subatracton,division and modulus'''

print("please enter the values ")
#lets get the values from the user 
while True:
   try:
     num1 = int(input("enter the 1st number:"))
     num2 = int(input("enter the 2nd number:"))
     break
   except ValueError:
     print("please enter the valid input")

#lets print the operations that can be performed by the calculator
print("please select an operation that you wanna perform")
print("1. Addition")
print("2. Subtraction")
print("3. Multiplication")
print("4. Division")
print("5. Modulus")




#now lets take the input from the user to perform the operations 
while True:
     operation = input("enter the operation you wanna perform")
     if operation in ["1","2","3","4","5"]:
           break
else:  print("please enter the valid input")
#now lets create the selection statements to perform the operations 
if operation == "1":
    result = num1 + num2
    print("the sum of the entered numbers is:",result)
elif operation == "2":
    result = num1 - num2
    print("the difference of the entered numbers is:",result)
elif operation == "3":
    print("the product of the entered numbers is:",num1 * num2)
elif operation == "4":
    print("the quotient of the entered numbers is:",num1 / num2)
elif operation == "5":
    print("the remainder of the entered numbers is:",num1 % num2)
else: 
    print("please enter the valid input")