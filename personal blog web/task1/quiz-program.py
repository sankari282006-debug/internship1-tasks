#to create a quiz program using python
# lets create a tuple of questions and answers
questions=[("1. what is the full form of RAM?"),
             ("2. what is full form of ACID?"),
            ( "3. what is the full form of CPU?")]
options=(("a. Random Access Memory","b. random automatic memory","c.random alloweess management","random access management"),
           ("a. Atomicity, Consistency, Isolation, Durability","b. Availability,init,dant,duration","c. aid,Consistency,increment,decreament","d. audicity,isolation,contant,Durability"),
           ("a. Central Processing Unit","b. Computer Processing Unit","c. Control Processing Unit","d. Core Processing Unit"))
answers=("A", "A", "A")
guesses=[]
score=0
question_num = 0

for ques in questions:
    print("\n")
    print(ques)
    for o in options[question_num]:
     print(o)
    guess=input("enter the ans(A,B,C,D):").upper()
    guesses.append(guess)
    if guess==answers[question_num]:
     print("correct!")
     score+=1
    else:
     print("wrong!")
     print(f"{answers[question_num]} is the correct answer")
    
     question_num+=1
print("your final score is:",score)


