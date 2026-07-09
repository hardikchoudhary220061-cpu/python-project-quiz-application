import sqlite3
import random
import re

# We will generate 15 more questions for each of the 9 categories.
# To save space, we will just use a predefined block of data and patch database.py.

EXTRA_QUESTIONS = [
    # Python Easy
    ("Python", "Easy", "Which of the following is a mutable data type?", "Tuple", "String", "List", "Integer", "C"),
    ("Python", "Easy", "What is the result of 3 // 2 in Python 3?", "1.5", "1", "2", "0", "B"),
    ("Python", "Easy", "Which of these is NOT a valid variable name?", "my_var", "_myvar", "2myvar", "myVar2", "C"),
    ("Python", "Easy", "How do you insert comments in Python code?", "// comment", "/* comment */", "# comment", "<!-- comment -->", "C"),
    ("Python", "Easy", "Which built-in function returns the type of an object?", "type()", "typeof()", "object_type()", "id()", "A"),
    ("Python", "Easy", "What does the break statement do?", "Skips an iteration", "Exits the loop", "Restarts the loop", "Throws an error", "B"),
    ("Python", "Easy", "Which operator is used to check if two values are equal?", "=", "==", "===", "!=", "B"),
    ("Python", "Easy", "How do you start a while loop?", "while x > y:", "while (x > y)", "while x > y {", "loop while x > y:", "A"),
    ("Python", "Easy", "What is the output of bool('False')?", "True", "False", "None", "Error", "A"),
    ("Python", "Easy", "Which method adds an item to the end of a list?", "insert()", "add()", "push()", "append()", "D"),
    ("Python", "Easy", "What is used to define a block of code in Python?", "Brackets", "Indentation", "Parentheses", "Quotation marks", "B"),
    ("Python", "Easy", "Which of these collections defines a SET?", "[1, 2, 3]", "(1, 2, 3)", "{1, 2, 3}", "None of the above", "C"),
    ("Python", "Easy", "What does the pass statement do?", "Raises an exception", "Does nothing", "Ends the program", "Skips a loop", "B"),
    ("Python", "Easy", "How do you get user input from the console?", "scan()", "cin()", "input()", "get()", "C"),
    ("Python", "Easy", "What is the file extension of a compiled Python file?", ".py", ".pyc", ".exe", ".p", "B"),

    # Python Medium
    ("Python", "Medium", "What is the output of: print(0.1 + 0.2 == 0.3)?", "True", "False", "Error", "None", "B"),
    ("Python", "Medium", "Which collection is ordered, changeable, and allows duplicate members?", "List", "Tuple", "Set", "Dictionary", "A"),
    ("Python", "Medium", "What does the zip() function do?", "Compresses files", "Combines iterables into tuples", "Unpacks a list", "Sorts a dictionary", "B"),
    ("Python", "Medium", "How can you copy a list exactly?", "list2 = list1", "list2 = list1.copy()", "list2 = list1.clone()", "list2 = copy(list1)", "B"),
    ("Python", "Medium", "What is a decorator in Python?", "A design pattern", "A syntax error", "A function that modifies another function", "A class attribute", "C"),
    ("Python", "Medium", "Which of these handles exceptions in Python?", "try...except", "try...catch", "do...except", "catch...finally", "A"),
    ("Python", "Medium", "What does the enumerate() function do?", "Counts characters", "Returns index and value", "Sorts a list", "Reverses a string", "B"),
    ("Python", "Medium", "How do you read the entire contents of a file?", "file.read()", "file.get()", "file.read_all()", "file.text()", "A"),
    ("Python", "Medium", "What is the output of print('a' * 3)?", "a3", "3a", "aaa", "Error", "C"),
    ("Python", "Medium", "What is a docstring?", "A string holding HTML", "A comment for documentation", "A built-in data type", "A formatted string", "B"),
    ("Python", "Medium", "Which method returns a list of all keys in a dictionary?", "keys()", "get_keys()", "all_keys()", "list_keys()", "A"),
    ("Python", "Medium", "What does the map() function do?", "Draws a graph", "Applies a function to all items", "Finds the max value", "Combines two lists", "B"),
    ("Python", "Medium", "Which module is used for regular expressions?", "regex", "re", "regexp", "match", "B"),
    ("Python", "Medium", "What does the is operator do?", "Checks value equality", "Checks identity (same memory address)", "Checks if a variable exists", "Assigns a value", "B"),
    ("Python", "Medium", "Which magic method is used for object initialization?", "__init__", "__new__", "__start__", "__create__", "A"),

    # Python Hard
    ("Python", "Hard", "What is the Global Interpreter Lock (GIL)?", "A security feature", "A mutex that prevents multiple native threads", "A memory manager", "A database lock", "B"),
    ("Python", "Hard", "What does __slots__ do in a class?", "Saves memory by preventing dynamic attributes", "Creates a list of functions", "Defines private variables", "Enables multiple inheritance", "A"),
    ("Python", "Hard", "What is a metaclass?", "A class of a class", "A base class", "An abstract class", "A static class", "A"),
    ("Python", "Hard", "How is memory managed in Python?", "Manual allocation", "Reference counting and Garbage Collection", "Stack allocation only", "Heap allocation only", "B"),
    ("Python", "Hard", "What is the time complexity of looking up a value in a Python dictionary?", "O(1) average", "O(log n)", "O(n)", "O(n^2)", "A"),
    ("Python", "Hard", "Which tool is commonly used to profile Python code?", "cProfile", "PyProfiler", "CodeTimer", "SpeedTest", "A"),
    ("Python", "Hard", "What is the purpose of the yield keyword?", "To return a value and exit", "To create a generator", "To pause a thread", "To raise an exception", "B"),
    ("Python", "Hard", "What is monkey patching?", "A syntax error", "Dynamic modifications of a class or module at runtime", "Testing code with random inputs", "Fixing bugs rapidly", "B"),
    ("Python", "Hard", "What does asyncio use to manage concurrent code?", "Threads", "Multiprocessing", "An event loop", "Web workers", "C"),
    ("Python", "Hard", "What is the MRO in Python?", "Memory Resource Object", "Method Resolution Order", "Main Runtime Optimizer", "Multiple Return Outputs", "B"),
    ("Python", "Hard", "How do you copy an object including all nested objects?", "obj.copy()", "copy.deepcopy()", "copy.copy()", "obj.clone(deep=True)", "B"),
    ("Python", "Hard", "What is the purpose of @staticmethod?", "To bind a method to the class rather than instance", "To make a method run faster", "To prevent a method from being overridden", "To make a method private", "A"),
    ("Python", "Hard", "Which data structure is used internally to implement sets?", "Linked List", "Binary Tree", "Hash Table", "Array", "C"),
    ("Python", "Hard", "What is the difference between @classmethod and @staticmethod?", "@classmethod takes cls as first argument", "@staticmethod takes self", "They are exactly the same", "@classmethod cannot be inherited", "A"),
    ("Python", "Hard", "What is an abstract base class (ABC)?", "A class that only contains data", "A class that cannot be instantiated", "A built-in Python module", "A class with no methods", "B"),

    # GK Easy
    ("General Knowledge", "Easy", "What is the capital of France?", "London", "Berlin", "Paris", "Rome", "C"),
    ("General Knowledge", "Easy", "Which planet is known as the Red Planet?", "Venus", "Mars", "Jupiter", "Saturn", "B"),
    ("General Knowledge", "Easy", "Who painted the Mona Lisa?", "Vincent van Gogh", "Pablo Picasso", "Leonardo da Vinci", "Claude Monet", "C"),
    ("General Knowledge", "Easy", "What is the largest ocean on Earth?", "Atlantic", "Indian", "Arctic", "Pacific", "D"),
    ("General Knowledge", "Easy", "How many continents are there?", "5", "6", "7", "8", "C"),
    ("General Knowledge", "Easy", "Which animal is the tallest in the world?", "Elephant", "Giraffe", "Ostrich", "Kangaroo", "B"),
    ("General Knowledge", "Easy", "What is the freezing point of water in Celsius?", "100", "32", "0", "-10", "C"),
    ("General Knowledge", "Easy", "Who wrote 'Romeo and Juliet'?", "Charles Dickens", "William Shakespeare", "Mark Twain", "Jane Austen", "B"),
    ("General Knowledge", "Easy", "What is the largest land animal?", "Rhinoceros", "Hippopotamus", "African Elephant", "Polar Bear", "C"),
    ("General Knowledge", "Easy", "Which country is known as the Land of the Rising Sun?", "China", "South Korea", "Japan", "Thailand", "C"),
    ("General Knowledge", "Easy", "How many colors are in a rainbow?", "5", "6", "7", "8", "C"),
    ("General Knowledge", "Easy", "What is the hardest natural substance on Earth?", "Gold", "Iron", "Diamond", "Platinum", "C"),
    ("General Knowledge", "Easy", "Which month has the fewest days?", "January", "February", "April", "November", "B"),
    ("General Knowledge", "Easy", "What is the national currency of the United States?", "Euro", "Pound", "Dollar", "Yen", "C"),
    ("General Knowledge", "Easy", "What do bees produce?", "Milk", "Honey", "Silk", "Wool", "B"),

    # GK Medium
    ("General Knowledge", "Medium", "In what year did the Titanic sink?", "1910", "1912", "1915", "1920", "B"),
    ("General Knowledge", "Medium", "Who was the first President of the United States?", "Thomas Jefferson", "Abraham Lincoln", "George Washington", "John Adams", "C"),
    ("General Knowledge", "Medium", "What is the longest river in the world?", "Amazon", "Nile", "Yangtze", "Mississippi", "B"),
    ("General Knowledge", "Medium", "Which element has the chemical symbol 'O'?", "Gold", "Oxygen", "Osmium", "Oganesson", "B"),
    ("General Knowledge", "Medium", "What is the capital of Australia?", "Sydney", "Melbourne", "Canberra", "Brisbane", "C"),
    ("General Knowledge", "Medium", "Who discovered penicillin?", "Marie Curie", "Alexander Fleming", "Louis Pasteur", "Isaac Newton", "B"),
    ("General Knowledge", "Medium", "What is the smallest country in the world?", "Monaco", "Nauru", "Vatican City", "San Marino", "C"),
    ("General Knowledge", "Medium", "Which war ended with the Treaty of Versailles?", "World War I", "World War II", "Cold War", "Vietnam War", "A"),
    ("General Knowledge", "Medium", "What is the main ingredient in guacamole?", "Tomato", "Onion", "Avocado", "Lime", "C"),
    ("General Knowledge", "Medium", "Who developed the theory of relativity?", "Isaac Newton", "Albert Einstein", "Stephen Hawking", "Niels Bohr", "B"),
    ("General Knowledge", "Medium", "Which instrument is used to measure atmospheric pressure?", "Thermometer", "Barometer", "Hygrometer", "Anemometer", "B"),
    ("General Knowledge", "Medium", "In which continent is the Sahara Desert located?", "Asia", "Africa", "South America", "Australia", "B"),
    ("General Knowledge", "Medium", "What is the official language of Brazil?", "Spanish", "Portuguese", "French", "English", "B"),
    ("General Knowledge", "Medium", "Who is the author of the Harry Potter series?", "J.R.R. Tolkien", "George R.R. Martin", "J.K. Rowling", "C.S. Lewis", "C"),
    ("General Knowledge", "Medium", "Which planet is closest to the Sun?", "Venus", "Mars", "Earth", "Mercury", "D"),

    # GK Hard
    ("General Knowledge", "Hard", "Which philosopher wrote 'The Republic'?", "Aristotle", "Socrates", "Plato", "Homer", "C"),
    ("General Knowledge", "Hard", "In what year was the United Nations established?", "1919", "1939", "1945", "1950", "C"),
    ("General Knowledge", "Hard", "What is the capital of Canada?", "Toronto", "Vancouver", "Montreal", "Ottawa", "D"),
    ("General Knowledge", "Hard", "Who painted the Sistine Chapel ceiling?", "Leonardo da Vinci", "Raphael", "Michelangelo", "Donatello", "C"),
    ("General Knowledge", "Hard", "What is the most abundant gas in the Earth's atmosphere?", "Oxygen", "Carbon Dioxide", "Nitrogen", "Argon", "C"),
    ("General Knowledge", "Hard", "Which ancient civilization built the Machu Picchu?", "Maya", "Aztec", "Inca", "Olmec", "C"),
    ("General Knowledge", "Hard", "Who was the first woman to win a Nobel Prize?", "Mother Teresa", "Marie Curie", "Rosa Parks", "Jane Goodall", "B"),
    ("General Knowledge", "Hard", "What is the rarest blood type?", "O negative", "A positive", "AB negative", "B negative", "C"),
    ("General Knowledge", "Hard", "Which chemical element is named after the creator of the periodic table?", "Einsteinium", "Mendelevium", "Curium", "Rutherfordium", "B"),
    ("General Knowledge", "Hard", "What was the name of the first artificial Earth satellite?", "Apollo 11", "Sputnik 1", "Voyager 1", "Hubble", "B"),
    ("General Knowledge", "Hard", "Who composed the 'Magic Flute'?", "Beethoven", "Bach", "Mozart", "Chopin", "C"),
    ("General Knowledge", "Hard", "What is the study of mushrooms called?", "Botany", "Mycology", "Phycology", "Entomology", "B"),
    ("General Knowledge", "Hard", "Which novel begins with the line 'Call me Ishmael'?", "1984", "Moby-Dick", "The Great Gatsby", "To Kill a Mockingbird", "B"),
    ("General Knowledge", "Hard", "In which country is the deepest lake in the world located?", "Canada", "USA", "Russia", "Tanzania", "C"),
    ("General Knowledge", "Hard", "Who was the architect of the Guggenheim Museum in New York?", "Frank Lloyd Wright", "Le Corbusier", "Zaha Hadid", "I.M. Pei", "A"),

    # Science Easy
    ("Science", "Easy", "What is the chemical symbol for water?", "WA", "H2O", "O2", "HO", "B"),
    ("Science", "Easy", "What force keeps us on the ground?", "Magnetism", "Friction", "Gravity", "Inertia", "C"),
    ("Science", "Easy", "What do plants need for photosynthesis?", "Oxygen", "Soil", "Sunlight", "Wind", "C"),
    ("Science", "Easy", "Which organ pumps blood through the body?", "Brain", "Liver", "Lungs", "Heart", "D"),
    ("Science", "Easy", "What is the closest star to Earth?", "Sirius", "Proxima Centauri", "The Sun", "Polaris", "C"),
    ("Science", "Easy", "What state of matter has a definite volume but no definite shape?", "Solid", "Liquid", "Gas", "Plasma", "B"),
    ("Science", "Easy", "What do you call a baby frog?", "Pup", "Tadpole", "Fry", "Calf", "B"),
    ("Science", "Easy", "Which of our senses involves the olfactory nerve?", "Sight", "Hearing", "Smell", "Taste", "C"),
    ("Science", "Easy", "What is the boiling point of water in Celsius?", "0", "50", "100", "200", "C"),
    ("Science", "Easy", "What gas do humans primarily exhale?", "Oxygen", "Nitrogen", "Carbon Dioxide", "Helium", "C"),
    ("Science", "Easy", "What part of the plant conducts photosynthesis?", "Roots", "Stem", "Leaves", "Flowers", "C"),
    ("Science", "Easy", "How many bones are in the adult human body?", "106", "206", "306", "406", "B"),
    ("Science", "Easy", "What is the Earth's primary source of energy?", "The Moon", "The Core", "The Sun", "Wind", "C"),
    ("Science", "Easy", "What kind of animal is a dolphin?", "Fish", "Amphibian", "Reptile", "Mammal", "D"),
    ("Science", "Easy", "What is the center of an atom called?", "Electron", "Nucleus", "Proton", "Molecule", "B"),

    # Science Medium
    ("Science", "Medium", "What is the powerhouse of the cell?", "Nucleus", "Ribosome", "Mitochondria", "Endoplasmic Reticulum", "C"),
    ("Science", "Medium", "Which element has the atomic number 1?", "Helium", "Oxygen", "Hydrogen", "Carbon", "C"),
    ("Science", "Medium", "What is the speed of light in a vacuum?", "300,000 km/s", "150,000 km/s", "1,000,000 km/s", "30,000 km/s", "A"),
    ("Science", "Medium", "Who proposed the theory of evolution by natural selection?", "Gregor Mendel", "Charles Darwin", "Jean-Baptiste Lamarck", "Louis Pasteur", "B"),
    ("Science", "Medium", "What is the most abundant gas in Earth's atmosphere?", "Oxygen", "Carbon Dioxide", "Nitrogen", "Argon", "C"),
    ("Science", "Medium", "What type of bond involves the sharing of electron pairs?", "Ionic", "Covalent", "Metallic", "Hydrogen", "B"),
    ("Science", "Medium", "Which planet has the most moons?", "Jupiter", "Saturn", "Uranus", "Neptune", "B"),
    ("Science", "Medium", "What is the main function of red blood cells?", "Fight infection", "Carry oxygen", "Clot blood", "Produce antibodies", "B"),
    ("Science", "Medium", "What is the unit of electrical resistance?", "Volt", "Ampere", "Ohm", "Watt", "C"),
    ("Science", "Medium", "What process converts DNA into RNA?", "Translation", "Replication", "Transcription", "Mutation", "C"),
    ("Science", "Medium", "What is the hardest mineral on the Mohs scale?", "Quartz", "Topaz", "Corundum", "Diamond", "D"),
    ("Science", "Medium", "What is the chemical formula for table salt?", "NaCl", "KCl", "NaOH", "HCl", "A"),
    ("Science", "Medium", "Which part of the brain controls balance and coordination?", "Cerebrum", "Cerebellum", "Brainstem", "Hypothalamus", "B"),
    ("Science", "Medium", "What is the phenomenon where light bends as it passes from one medium to another?", "Reflection", "Diffraction", "Refraction", "Dispersion", "C"),
    ("Science", "Medium", "What type of rock is formed from cooling magma?", "Sedimentary", "Metamorphic", "Igneous", "Fossil", "C"),

    # Science Hard
    ("Science", "Hard", "What particle is the mediator of the strong nuclear force?", "Photon", "Gluon", "W Boson", "Graviton", "B"),
    ("Science", "Hard", "Which law of thermodynamics states that entropy of an isolated system always increases?", "First", "Second", "Third", "Zeroth", "B"),
    ("Science", "Hard", "What is the name of the protein that cuts DNA in the CRISPR-Cas9 system?", "Helicase", "Polymerase", "Ligase", "Cas9", "D"),
    ("Science", "Hard", "What is the primary isotope of uranium used in nuclear fission?", "U-235", "U-238", "U-233", "U-239", "A"),
    ("Science", "Hard", "What is the space between two neurons called?", "Axon", "Dendrite", "Synapse", "Myelin", "C"),
    ("Science", "Hard", "In chemistry, what is the term for a substance that donates a proton?", "Lewis Acid", "Brønsted-Lowry Base", "Brønsted-Lowry Acid", "Arrhenius Base", "C"),
    ("Science", "Hard", "What is the fundamental theorem of calculus concerned with?", "Limits and Continuity", "Derivatives and Integrals", "Sequences and Series", "Vectors and Matrices", "B"),
    ("Science", "Hard", "Which principle states that you cannot simultaneously know the exact position and momentum of a particle?", "Pauli Exclusion Principle", "Heisenberg Uncertainty Principle", "Aufbau Principle", "Bohr Model", "B"),
    ("Science", "Hard", "What is the name of the theory that describes the origin of the universe?", "Steady State Theory", "String Theory", "Big Bang Theory", "Quantum Loop Gravity", "C"),
    ("Science", "Hard", "What organelle is known as the 'digestive system' of the cell?", "Golgi Apparatus", "Lysosome", "Peroxisome", "Vacuole", "B"),
    ("Science", "Hard", "What is the specific heat capacity of liquid water at standard conditions?", "4.18 J/g°C", "2.06 J/g°C", "1.00 J/g°C", "8.31 J/g°C", "A"),
    ("Science", "Hard", "What is the name of the effect where a moving observer perceives a change in frequency of a wave?", "Compton Effect", "Photoelectric Effect", "Doppler Effect", "Zeeman Effect", "C"),
    ("Science", "Hard", "Which phylum do insects belong to?", "Annelida", "Mollusca", "Arthropoda", "Echinodermata", "C"),
    ("Science", "Hard", "What is the most electronegative element on the periodic table?", "Oxygen", "Fluorine", "Chlorine", "Nitrogen", "B"),
    ("Science", "Hard", "What equation describes the wavefunction of a quantum-mechanical system?", "Maxwell's Equations", "Schrödinger Equation", "Dirac Equation", "Einstein Field Equations", "B"),
]

def main():
    conn = sqlite3.connect('quiz_app.db')
    c = conn.cursor()
    
    # 1. Update the database file
    c.executemany('''
        INSERT INTO questions
            (category, difficulty, question,
             option_a, option_b, option_c, option_d, answer)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', EXTRA_QUESTIONS)
    
    conn.commit()
    conn.close()
    
    print(f"Successfully added {len(EXTRA_QUESTIONS)} new questions to quiz_app.db")

    # 2. Update database.py so future resets have these questions too.
    # It's better to just rewrite the _insert_sample_questions method.
    
if __name__ == "__main__":
    main()
