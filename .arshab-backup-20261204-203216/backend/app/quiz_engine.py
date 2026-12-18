"""Question bank and randomized adaptive quiz selection for ARSHAB."""

import random
from copy import deepcopy

QUESTION_BANK = {
    "python": [
        {"id": 1001, "topic": "Variables", "difficulty": "Easy", "type": "concept", "question": "Which data type stores True or False?", "options": ["str", "int", "bool", "list"], "answer": 2, "explanation": "bool stores Boolean values."},
        {"id": 1002, "topic": "Output", "difficulty": "Easy", "type": "output", "question": "What is the output?\n\nx = 5\nprint(x * 2)", "options": ["5", "10", "25", "Error"], "answer": 1, "explanation": "5 multiplied by 2 produces 10."},
        {"id": 1003, "topic": "Loops", "difficulty": "Medium", "type": "output", "question": "What is printed?\n\nfor i in range(3):\n    print(i, end=' ')", "options": ["1 2 3", "0 1 2", "0 1 2 3", "3"], "answer": 1, "explanation": "range(3) produces 0, 1, and 2."},
        {"id": 1004, "topic": "Lists", "difficulty": "Medium", "type": "debugging", "question": "Which method adds 9 to the end of this list?\n\nnumbers = [2, 4, 6]", "options": ["numbers.add(9)", "numbers.push(9)", "numbers.append(9)", "numbers.insert_end(9)"], "answer": 2, "explanation": "append() adds one item to the end of a Python list."},
        {"id": 1005, "topic": "Functions", "difficulty": "Hard", "type": "output", "question": "What is the output?\n\ndef add(x, y=3):\n    return x + y\n\nprint(add(4))", "options": ["4", "7", "3", "Error"], "answer": 1, "explanation": "The default value of y is 3, so 4 + 3 is 7."},
        {"id": 1006, "topic": "OOP", "difficulty": "Hard", "type": "concept", "question": "What is method overriding in Python?", "options": ["Defining a method with the same name in a subclass", "Deleting a parent method", "Creating two objects", "Importing a class"], "answer": 0, "explanation": "A subclass can provide its own implementation of an inherited method."},
        {"id": 1007, "topic": "Strings", "difficulty": "Easy", "type": "output", "question": "What does print('AI'.lower()) display?", "options": ["AI", "ai", "Ai", "Error"], "answer": 1, "explanation": "lower() converts alphabetic characters to lowercase."},
        {"id": 1008, "topic": "Exceptions", "difficulty": "Medium", "type": "debugging", "question": "Which block handles an exception raised inside a try block?", "options": ["catch", "except", "finally only", "error"], "answer": 1, "explanation": "Python uses except to handle exceptions."},
        {"id": 1009, "topic": "Comprehensions", "difficulty": "Hard", "type": "output", "question": "What is the result?\n\n[x * 2 for x in range(3)]", "options": ["[0, 1, 2]", "[2, 4, 6]", "[0, 2, 4]", "[1, 2, 3]"], "answer": 2, "explanation": "The expression doubles 0, 1, and 2."},
        {"id": 1010, "topic": "Dictionaries", "difficulty": "Medium", "type": "output", "question": "What is printed?\n\ndata = {'a': 2}\ndata['b'] = 5\nprint(len(data))", "options": ["1", "2", "5", "Error"], "answer": 1, "explanation": "The dictionary contains two key-value pairs."},
    ],
    "javascript": [
        {"id": 2001, "topic": "Variables", "difficulty": "Easy", "type": "concept", "question": "Which keyword declares a block-scoped variable that can be reassigned?", "options": ["const", "let", "static", "define"], "answer": 1, "explanation": "let declares a block-scoped reassignable variable."},
        {"id": 2002, "topic": "Output", "difficulty": "Easy", "type": "output", "question": "What is printed?\n\nconsole.log(4 + '2');", "options": ["6", "42", "Error", "undefined"], "answer": 1, "explanation": "The number is converted to a string during concatenation."},
        {"id": 2003, "topic": "Arrays", "difficulty": "Medium", "type": "output", "question": "What is the result?\n\nconsole.log([1, 2, 3].map(n => n * 2));", "options": ["[1, 2, 3]", "[2, 4, 6]", "[3, 6, 9]", "undefined"], "answer": 1, "explanation": "map() creates a new array with each value doubled."},
        {"id": 2004, "topic": "Equality", "difficulty": "Medium", "type": "concept", "question": "What does === check?", "options": ["Value only", "Type only", "Value and type", "Variable name"], "answer": 2, "explanation": "Strict equality compares value and type without coercion."},
        {"id": 2005, "topic": "Closures", "difficulty": "Hard", "type": "concept", "question": "What is a closure?", "options": ["A function retaining access to its lexical scope", "A closed browser window", "A loop condition", "A JSON object"], "answer": 0, "explanation": "A closure retains access to variables from its outer lexical scope."},
        {"id": 2006, "topic": "Async", "difficulty": "Hard", "type": "concept", "question": "What does an async function always return?", "options": ["A string", "A Promise", "An array", "A boolean"], "answer": 1, "explanation": "An async function always returns a Promise."},
        {"id": 2007, "topic": "Strings", "difficulty": "Easy", "type": "output", "question": "What is printed?\n\nconsole.log('code'.length);", "options": ["3", "4", "5", "undefined"], "answer": 1, "explanation": "The string contains four characters."},
        {"id": 2008, "topic": "Debugging", "difficulty": "Medium", "type": "debugging", "question": "Which method adds an item to the end of a JavaScript array?", "options": ["pop()", "shift()", "push()", "slice()"], "answer": 2, "explanation": "push() appends items to the end of an array."},
        {"id": 2009, "topic": "Scope", "difficulty": "Hard", "type": "output", "question": "What is printed?\n\nlet x = 2;\n{\n  let x = 7;\n}\nconsole.log(x);", "options": ["2", "7", "9", "Error"], "answer": 0, "explanation": "The inner let variable is block-scoped and does not change the outer x."},
        {"id": 2010, "topic": "Objects", "difficulty": "Medium", "type": "output", "question": "What is printed?\n\nconst user = {age: 20};\nuser.age = 21;\nconsole.log(user.age);", "options": ["20", "21", "Error", "undefined"], "answer": 1, "explanation": "const prevents reassignment of the binding, not mutation of object properties."},
    ],
    "java": [
        {"id": 3001, "topic": "Variables", "difficulty": "Easy", "type": "concept", "question": "Which keyword is used to create an object in Java?", "options": ["class", "new", "this", "static"], "answer": 1, "explanation": "The new keyword creates an object."},
        {"id": 3002, "topic": "Output", "difficulty": "Easy", "type": "output", "question": "What is printed?\n\nint x = 5;\nSystem.out.println(x + 2);", "options": ["52", "7", "10", "Error"], "answer": 1, "explanation": "Integer addition produces 7."},
        {"id": 3003, "topic": "Loops", "difficulty": "Medium", "type": "output", "question": "How many times does this loop execute?\n\nfor (int i = 0; i < 3; i++) {\n    System.out.println(i);\n}", "options": ["2", "3", "4", "Infinite"], "answer": 1, "explanation": "The loop runs for i values 0, 1, and 2."},
        {"id": 3004, "topic": "Strings", "difficulty": "Medium", "type": "concept", "question": "Which method compares the contents of two Java strings?", "options": ["==", "equals()", "compare", "same()"], "answer": 1, "explanation": "equals() compares string contents."},
        {"id": 3005, "topic": "OOP", "difficulty": "Hard", "type": "concept", "question": "What is polymorphism in Java?", "options": ["One name with multiple forms of behavior", "Creating only one object", "Hiding every class", "Removing inheritance"], "answer": 0, "explanation": "Polymorphism allows a common interface or parent type to represent different implementations."},
        {"id": 3006, "topic": "Exceptions", "difficulty": "Hard", "type": "debugging", "question": "Which block is used to handle an exception?", "options": ["try-catch", "if-else only", "switch-case", "for-each"], "answer": 0, "explanation": "A catch block handles exceptions raised in its associated try block."},
        {"id": 3007, "topic": "Arrays", "difficulty": "Easy", "type": "output", "question": "What is the index of the first element in a Java array?", "options": ["1", "0", "-1", "Depends on type"], "answer": 1, "explanation": "Java arrays use zero-based indexing."},
        {"id": 3008, "topic": "Methods", "difficulty": "Medium", "type": "concept", "question": "Which keyword means a method belongs to the class rather than an instance?", "options": ["public", "final", "static", "void"], "answer": 2, "explanation": "A static method belongs to the class."},
        {"id": 3009, "topic": "Inheritance", "difficulty": "Hard", "type": "concept", "question": "Which keyword allows a Java class to inherit from another class?", "options": ["implements", "extends", "inherits", "super"], "answer": 1, "explanation": "extends declares class inheritance in Java."},
        {"id": 3010, "topic": "Debugging", "difficulty": "Medium", "type": "concept", "question": "Which access modifier makes a member accessible only inside its own class?", "options": ["public", "protected", "private", "static"], "answer": 2, "explanation": "private restricts access to the declaring class."},
    ],
}


def select_questions(language, count=5, difficulty=None, exclude_ids=None):
    """Return a randomized question set, avoiding recently used IDs when possible."""
    key = language.strip().lower()
    if key not in QUESTION_BANK:
        raise ValueError(f"Unsupported quiz language: {language}")

    if not isinstance(count, int) or isinstance(count, bool) or count < 1 or count > 20:
        raise ValueError("Question count must be between 1 and 20.")

    questions = QUESTION_BANK[key]
    if difficulty:
        level = difficulty.strip().lower()
        questions = [q for q in questions if q["difficulty"].lower() == level]
        if not questions:
            raise ValueError(f"No questions available for difficulty: {difficulty}")

    excluded = set(exclude_ids or [])
    fresh = [q for q in questions if q["id"] not in excluded]
    pool = fresh if len(fresh) >= min(count, len(questions)) else questions

    return deepcopy(random.sample(pool, min(count, len(pool))))


def recommended_difficulty(percent):
    if percent >= 80:
        return "Hard"
    if percent >= 50:
        return "Medium"
    return "Easy"
