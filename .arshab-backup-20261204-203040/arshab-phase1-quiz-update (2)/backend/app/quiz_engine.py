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
        {"id": 1011, "topic": "Tuples", "difficulty": "Easy", "type": "concept", "question": "Which statement about a Python tuple is correct?", "options": ["It is immutable", "It is always numeric", "It is a function", "It is unordered"], "answer": 0, "explanation": "A tuple cannot be changed after it is created."},
        {"id": 1012, "topic": "Conditions", "difficulty": "Easy", "type": "output", "question": "What is printed?\n\nage = 18\nprint(age >= 18)", "options": ["True", "False", "18", "Error"], "answer": 0, "explanation": "18 is greater than or equal to 18, so the expression is True."},
        {"id": 1013, "topic": "Strings", "difficulty": "Easy", "type": "debugging", "question": "Which expression converts the text '42' into an integer?", "options": ["str('42')", "int('42')", "float_text('42')", "number('42')"], "answer": 1, "explanation": "int() converts a valid numeric string into an integer."},
        {"id": 1014, "topic": "Functions", "difficulty": "Medium", "type": "output", "question": "What is printed?\n\ndef double(n):\n    return n * 2\n\nprint(double(6))", "options": ["6", "8", "12", "66"], "answer": 2, "explanation": "The function returns 6 multiplied by 2, which is 12."},
        {"id": 1015, "topic": "Dictionaries", "difficulty": "Medium", "type": "output", "question": "What is printed?\n\nprofile = {'name': 'Sam', 'age': 20}\nprint(profile.get('city', 'NA'))", "options": ["None", "city", "NA", "KeyError"], "answer": 2, "explanation": "dict.get() returns the supplied default when the key is missing."},
        {"id": 1016, "topic": "Loops", "difficulty": "Medium", "type": "debugging", "question": "Which keyword skips the rest of the current loop iteration?", "options": ["break", "continue", "pass", "return"], "answer": 1, "explanation": "continue moves directly to the next loop iteration."},
        {"id": 1017, "topic": "Sets", "difficulty": "Medium", "type": "output", "question": "What is the length of this set?\n\nvalues = {2, 2, 4, 4, 6}\nprint(len(values))", "options": ["5", "4", "3", "2"], "answer": 2, "explanation": "A set stores unique values, so it contains 2, 4, and 6."},
        {"id": 1018, "topic": "OOP", "difficulty": "Hard", "type": "concept", "question": "What does super() commonly provide inside a Python subclass?", "options": ["Access to the parent implementation", "A new global variable", "Automatic file handling", "A loop shortcut"], "answer": 0, "explanation": "super() lets a subclass call methods from its parent class according to the method resolution order."},
        {"id": 1019, "topic": "Decorators", "difficulty": "Hard", "type": "concept", "question": "What is a common purpose of a Python decorator?", "options": ["Modify or extend callable behavior", "Convert every value to a string", "Create a database table", "Stop all exceptions"], "answer": 0, "explanation": "A decorator wraps a callable to add behavior without rewriting its core implementation."},
        {"id": 1020, "topic": "Exceptions", "difficulty": "Hard", "type": "output", "question": "What is printed?\n\ntry:\n    print(10 // 0)\nexcept ZeroDivisionError:\n    print('Handled')", "options": ["0", "10", "Handled", "The program prints nothing"], "answer": 2, "explanation": "Integer division by zero raises ZeroDivisionError, which the except block handles."},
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
        {"id": 2011, "topic": "Arrays", "difficulty": "Easy", "type": "output", "question": "What is printed?\n\nconsole.log([3, 5, 7].length);", "options": ["2", "3", "7", "undefined"], "answer": 1, "explanation": "The array contains three elements, so its length is 3."},
        {"id": 2012, "topic": "Variables", "difficulty": "Easy", "type": "concept", "question": "Which keyword declares a variable that cannot be reassigned?", "options": ["let", "var", "const", "new"], "answer": 2, "explanation": "const prevents reassignment of the variable binding."},
        {"id": 2013, "topic": "Strings", "difficulty": "Easy", "type": "debugging", "question": "Which method converts a JavaScript string to uppercase?", "options": ["upper()", "toUpperCase()", "capitalize()", "uppercase()"], "answer": 1, "explanation": "toUpperCase() returns a new string with uppercase letters."},
        {"id": 2014, "topic": "Arrays", "difficulty": "Medium", "type": "output", "question": "What is printed?\n\nconsole.log([1, 2, 3].filter(n => n > 1));", "options": ["[1]", "[2, 3]", "[1, 2, 3]", "[ ]"], "answer": 1, "explanation": "filter() returns the elements that satisfy the condition n > 1."},
        {"id": 2015, "topic": "Equality", "difficulty": "Medium", "type": "output", "question": "What is printed?\n\nconsole.log(typeof null);", "options": ["null", "undefined", "object", "boolean"], "answer": 2, "explanation": "typeof null is a long-standing JavaScript behavior that returns 'object'."},
        {"id": 2016, "topic": "Objects", "difficulty": "Medium", "type": "concept", "question": "Which method returns an array of an object's own enumerable property names?", "options": ["Object.keys()", "Object.valuesOnly()", "Array.fromKeys()", "keys(Object)"], "answer": 0, "explanation": "Object.keys(object) returns an array of the object's own enumerable string-keyed property names."},
        {"id": 2017, "topic": "Functions", "difficulty": "Medium", "type": "debugging", "question": "Which array method runs a callback for each element without creating a transformed array?", "options": ["map()", "filter()", "forEach()", "reduce()"], "answer": 2, "explanation": "forEach() executes a callback for each element and returns undefined."},
        {"id": 2018, "topic": "Promises", "difficulty": "Hard", "type": "concept", "question": "What does Promise.race() settle based on?", "options": ["The first input promise to settle", "The last promise to finish", "Only fulfilled promises", "The alphabetic order of values"], "answer": 0, "explanation": "Promise.race() adopts the state and value or reason of the first input promise that settles."},
        {"id": 2019, "topic": "Closures", "difficulty": "Hard", "type": "output", "question": "What is printed?\n\nfunction makeCounter() {\n  let count = 0;\n  return () => ++count;\n}\nconst next = makeCounter();\nconsole.log(next(), next());", "options": ["0 1", "1 2", "2 2", "undefined undefined"], "answer": 1, "explanation": "The returned function closes over count and increments the same variable on each call."},
        {"id": 2020, "topic": "Async", "difficulty": "Hard", "type": "concept", "question": "Where does a rejected promise go when it is awaited inside a try block?", "options": ["The matching catch block", "The finally block only", "A new browser tab", "It is silently ignored"], "answer": 0, "explanation": "A rejection from await throws at that point and can be handled by the surrounding catch block."},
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
        {"id": 3011, "topic": "Data Types", "difficulty": "Easy", "type": "concept", "question": "Which Java type stores a single true or false value?", "options": ["int", "boolean", "char", "String"], "answer": 1, "explanation": "The primitive boolean type stores true or false."},
        {"id": 3012, "topic": "Operators", "difficulty": "Easy", "type": "output", "question": "What is printed?\n\nSystem.out.println(9 % 4);", "options": ["1", "2", "2.25", "3"], "answer": 0, "explanation": "The remainder when 9 is divided by 4 is 1."},
        {"id": 3013, "topic": "Strings", "difficulty": "Easy", "type": "debugging", "question": "Which expression compares two Java strings by content?", "options": ["first == second", "first.equals(second)", "first = second", "same(first, second)"], "answer": 1, "explanation": "String.equals() compares the character content of two strings."},
        {"id": 3014, "topic": "Arrays", "difficulty": "Medium", "type": "output", "question": "What is printed?\n\nint[] nums = {4, 8, 12};\nSystem.out.println(nums[1]);", "options": ["4", "8", "12", "1"], "answer": 1, "explanation": "Java arrays are zero-indexed, so index 1 refers to the second element, 8."},
        {"id": 3015, "topic": "Loops", "difficulty": "Medium", "type": "output", "question": "How many times does this loop run?\n\nfor (int i = 1; i <= 4; i++) {\n    System.out.println(i);\n}", "options": ["3", "4", "5", "Infinite"], "answer": 1, "explanation": "The loop runs for i values 1, 2, 3, and 4."},
        {"id": 3016, "topic": "OOP", "difficulty": "Medium", "type": "concept", "question": "What is encapsulation in object-oriented programming?", "options": ["Bundling data and methods with controlled access", "Running multiple loops", "Converting code to machine language", "Creating only static methods"], "answer": 0, "explanation": "Encapsulation bundles state and behavior while controlling access to an object's data."},
        {"id": 3017, "topic": "Collections", "difficulty": "Medium", "type": "concept", "question": "Which Java collection does not allow duplicate elements?", "options": ["ArrayList", "LinkedList", "HashSet", "Vector"], "answer": 2, "explanation": "A Set models unique elements; HashSet is a common implementation."},
        {"id": 3018, "topic": "Inheritance", "difficulty": "Hard", "type": "concept", "question": "Which statement about Java class inheritance is correct?", "options": ["A class can extend multiple classes", "A class can extend one class", "Interfaces cannot be implemented", "Constructors are inherited"], "answer": 1, "explanation": "Java classes have single class inheritance, though they can implement multiple interfaces."},
        {"id": 3019, "topic": "Exceptions", "difficulty": "Hard", "type": "debugging", "question": "Which keyword explicitly raises an exception in Java?", "options": ["throws", "throw", "catch", "finally"], "answer": 1, "explanation": "throw is used to explicitly throw an exception object; throws declares possible exceptions."},
        {"id": 3020, "topic": "OOP", "difficulty": "Hard", "type": "concept", "question": "What is method overloading in Java?", "options": ["Same method name with different parameter lists", "Replacing a parent method in a subclass", "Making every method static", "Calling a method recursively"], "answer": 0, "explanation": "Overloaded methods share a name but differ in their parameter lists."},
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
