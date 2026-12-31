from datetime import datetime
from zoneinfo import ZoneInfo

import re
import os
import random
import sqlite3
import smtplib

from email.message import EmailMessage
from datetime import datetime
from functools import wraps

from dotenv import load_dotenv

from itsdangerous import (
    URLSafeTimedSerializer,
    SignatureExpired,
    BadSignature
)
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from flask import (
    Flask, render_template, request, jsonify,
    session, redirect, url_for
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)
from flask_wtf.csrf import CSRFProtect

# --------------------------------
# LOAD ENVIRONMENT VARIABLES
# --------------------------------

load_dotenv()

# --------------------------------
# INITIALIZE FLASK
# --------------------------------

app = Flask(__name__)
csrf = CSRFProtect(app)
limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=[],
    storage_uri="memory://"
)



app.secret_key = os.getenv("SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("SECRET_KEY is missing. Check your .env file.")

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = (
    os.getenv("SESSION_COOKIE_SECURE", "False").lower() == "true"
)
# --------------------------------
# EMAIL CONFIGURATION
# --------------------------------

MAIL_SERVER = os.getenv("MAIL_SERVER", "smtp.gmail.com")
MAIL_PORT = int(os.getenv("MAIL_PORT","587"))
MAIL_USERNAME = os.getenv("MAIL_USERNAME")
MAIL_PASSWORD = os.getenv("MAIL_PASSWORD")


# --------------------------------
# PASSWORD RESET TOKEN
# --------------------------------

serializer = URLSafeTimedSerializer(app.secret_key)


# --------------------------------
# SEND PASSWORD RESET EMAIL
# --------------------------------

def send_reset_email(receiver_email, reset_link):

    message = EmailMessage()

    message["Subject"] = "Password Reset - Adaptive Quiz Generator"
    message["From"] = MAIL_USERNAME
    message["To"] = receiver_email

    message.set_content(f"""
Hello,

We received a request to reset your password.

Click the link below to create a new password:

{reset_link}

This link expires in 30 minutes.

If you did not request this, you can ignore this email.

Thank you,
Adaptive Quiz Generator
""")

    with smtplib.SMTP(MAIL_SERVER, MAIL_PORT,timeout=20) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(MAIL_USERNAME, MAIL_PASSWORD)
        server.send_message(message)
# --------------------------------
# DATABASE
# --------------------------------
DATABASE = os.getenv("DATABASE_PATH", "quiz_history.db")
DATABASE_URL = os.getenv("DATABASE_URL")
if DATABASE_URL:
    import psycopg
    from psycopg.rows import dict_row

# --------------------------------
# LOGIN REQUIRED DECORATOR
# --------------------------------

# --------------------------------
# QUESTION BANK
# --------------------------------


    
                # --------------------------------
# QUESTION BANK
# --------------------------------

def Q(question, options, answer, explanation):
    return {
        "question": question,
        "options": options,
        "answer": answer,
        "explanation": explanation
    }


quiz_questions = {

    # =================================
    # HTML
    # =================================

    "HTML": {

        "Easy": [
            Q("What does HTML stand for?",
              ["Hyper Text Markup Language", "High Text Machine Language", "Hyperlinks Text Mark Language", "Home Tool Markup Language"],
              "Hyper Text Markup Language", "HTML stands for Hyper Text Markup Language."),

            Q("Which tag creates a paragraph?",
              ["<p>", "<h1>", "<br>", "<div>"],
              "<p>", "The p tag defines a paragraph."),

            Q("Which tag creates a hyperlink?",
              ["<a>", "<link>", "<href>", "<url>"],
              "<a>", "The anchor tag creates hyperlinks."),

            Q("Which tag displays the largest heading?",
              ["<h6>", "<head>", "<h1>", "<heading>"],
              "<h1>", "H1 represents the highest-level heading."),

            Q("Which tag inserts an image?",
              ["<image>", "<img>", "<picture>", "<src>"],
              "<img>", "The img tag embeds an image."),

            Q("Which tag creates an unordered list?",
              ["<ol>", "<ul>", "<li>", "<list>"],
              "<ul>", "The ul tag creates a bulleted list."),

            Q("Which tag creates a line break?",
              ["<break>", "<lb>", "<br>", "<hr>"],
              "<br>", "The br tag inserts a line break."),

            Q("Which attribute specifies an image description?",
              ["src", "alt", "href", "width"],
              "alt", "Alt provides alternative text for an image."),

            Q("Which tag defines the document body?",
              ["<body>", "<main>", "<html>", "<section>"],
              "<body>", "The body contains the visible document content."),

            Q("Which declaration specifies HTML5?",
              ["<html5>", "<!DOCTYPE html>", "<doctype>", "<html version='5'>"],
              "<!DOCTYPE html>", "The doctype declaration identifies an HTML document.")
        ],

        "Medium": [
            Q("Which attribute specifies an image location?",
              ["src", "href", "alt", "link"],
              "src", "The src attribute specifies the image source."),

            Q("Which tag defines a table row?",
              ["<td>", "<tr>", "<th>", "<table>"],
              "<tr>", "TR defines a table row."),

            Q("Which input type hides entered characters?",
              ["text", "password", "hidden", "email"],
              "password", "Password inputs mask entered characters."),

            Q("Which tag defines a table header cell?",
              ["<td>", "<tr>", "<th>", "<thead>"],
              "<th>", "TH defines a header cell."),

            Q("Which attribute opens a link in a new tab?",
              ["target='_blank'", "newtab", "open='new'", "tab='new'"],
              "target='_blank'", "The target attribute can open a link in a new tab."),

            Q("Which tag is used to create a form?",
              ["<input>", "<form>", "<fieldset>", "<label>"],
              "<form>", "The form element groups form controls."),

            Q("Which semantic tag represents navigation links?",
              ["<nav>", "<aside>", "<footer>", "<span>"],
              "<nav>", "The nav element represents navigation sections."),

            Q("Which tag defines an option inside a select menu?",
              ["<choice>", "<option>", "<select-item>", "<input>"],
              "<option>", "The option element defines a selectable choice."),

            Q("Which attribute makes a field mandatory?",
              ["required", "checked", "selected", "readonly"],
              "required", "Required makes the field mandatory."),

            Q("Which tag is used to include JavaScript?",
              ["<javascript>", "<script>", "<js>", "<code>"],
              "<script>", "The script element embeds or references JavaScript.")
        ],

        "Hard": [
            Q("Which attribute makes an input field mandatory?",
              ["required", "validate", "must", "checked"],
              "required", "Required enables mandatory field validation."),

            Q("Which tag embeds another webpage?",
              ["<iframe>", "<frame>", "<embedpage>", "<web>"],
              "<iframe>", "Iframe embeds another browsing context."),

            Q("Which attribute provides alternative image text?",
              ["title", "alt", "name", "description"],
              "alt", "Alt text provides an accessible image alternative."),

            Q("Which attribute connects a label to an input?",
              ["for", "name", "value", "class"],
              "for", "The label's for attribute matches the input ID."),

            Q("Which element provides a disclosure widget?",
              ["<details>", "<summary>", "<dialog>", "<aside>"],
              "<details>", "Details creates a disclosure widget."),

            Q("Which attribute enables native form validation?",
              ["novalidate", "required", "disable", "skip"],
              "required", "Required participates in native form validation."),

            Q("Which tag defines a machine-readable date or time?",
              ["<time>", "<date>", "<clock>", "<datetime>"],
              "<time>", "The time element represents dates and times."),

            Q("Which attribute associates an input with a datalist?",
              ["list", "options", "data", "source"],
              "list", "The list attribute references a datalist ID."),

            Q("Which element represents independent self-contained content?",
              ["<article>", "<span>", "<b>", "<label>"],
              "<article>", "Article represents self-contained content."),

            Q("Which attribute specifies a form submission URL?",
              ["action", "method", "target", "enctype"],
              "action", "The action attribute specifies where form data is submitted.")
        ]
    },


    # =================================
    # CSS
    # =================================

    "CSS": {

        "Easy": [
            Q("What does CSS stand for?",
              ["Cascading Style Sheets", "Computer Style System", "Creative Style Sheets", "Colorful Style Sheets"],
              "Cascading Style Sheets", "CSS stands for Cascading Style Sheets."),

            Q("Which property changes text color?",
              ["font", "color", "background", "text"],
              "color", "Color changes the foreground text color."),

            Q("Which symbol selects an ID?",
              [".", "#", "*", "&"],
              "#", "The hash symbol selects an ID."),

            Q("Which symbol selects a class?",
              ["#", ".", "*", "$"],
              ".", "The dot selects a class."),

            Q("Which property changes background color?",
              ["color", "background-color", "font-color", "bg"],
              "background-color", "Background-color sets the background color."),

            Q("Which property changes text size?",
              ["font-size", "text-style", "size", "font-weight"],
              "font-size", "Font-size controls text size."),

            Q("Which property makes text bold?",
              ["font-style", "font-weight", "text-bold", "weight"],
              "font-weight", "Font-weight controls text thickness."),

            Q("Which property centers text horizontally?",
              ["text-align", "align", "position", "float"],
              "text-align", "Text-align controls horizontal text alignment."),

            Q("Which property adds space outside an element?",
              ["padding", "margin", "border", "width"],
              "margin", "Margin creates space outside an element."),

            Q("Which property rounds element corners?",
              ["border-radius", "corner", "round", "border-style"],
              "border-radius", "Border-radius rounds element corners.")
        ],

        "Medium": [
            Q("Which property creates space inside an element?",
              ["margin", "padding", "border", "outline"],
              "padding", "Padding creates space between content and border."),

            Q("Which layout system is one-dimensional?",
              ["Grid", "Flexbox", "Float", "Position"],
              "Flexbox", "Flexbox is designed for one-dimensional layouts."),

            Q("Which property controls stacking order?",
              ["position", "z-index", "display", "overflow"],
              "z-index", "Z-index controls stacking order."),

            Q("Which property hides an element completely?",
              ["visibility", "display: none", "opacity", "overflow"],
              "display: none", "Display none removes the element from layout."),

            Q("Which unit is relative to the root font size?",
              ["px", "em", "rem", "%"],
              "rem", "Rem is relative to the root element's font size."),

            Q("Which pseudo-class selects an element on mouse hover?",
              [":active", ":hover", ":focus", ":visited"],
              ":hover", "Hover applies styles when the pointer is over an element."),

            Q("Which property controls content overflow?",
              ["overflow", "display", "float", "clear"],
              "overflow", "Overflow controls content that exceeds an element's box."),

            Q("Which property sets the maximum width?",
              ["width-max", "max-width", "maximum", "limit-width"],
              "max-width", "Max-width limits the width of an element."),

            Q("Which display value creates a grid container?",
              ["block", "flex", "grid", "inline"],
              "grid", "Display grid creates a grid formatting context."),

            Q("Which property controls transparency?",
              ["opacity", "visibility", "filter", "color"],
              "opacity", "Opacity controls element transparency.")
        ],

        "Hard": [
            Q("Which CSS feature defines reusable custom properties?",
              ["Variables", "Selectors", "Transitions", "Filters"],
              "Variables", "CSS custom properties are reusable variables."),

            Q("Which selector has the highest specificity here?",
              ["Element", "Class", "ID", "Universal"],
              "ID", "An ID selector has higher specificity."),

            Q("Which property defines grid column sizes?",
              ["grid-template-columns", "grid-column-gap", "grid-auto-flow", "grid-area"],
              "grid-template-columns", "It defines the grid's column tracks."),

            Q("Which rule defines a CSS animation sequence?",
              ["@media", "@keyframes", "@import", "@supports"],
              "@keyframes", "Keyframes define animation stages."),

            Q("Which property controls transition duration?",
              ["transition-time", "transition-duration", "animation-delay", "duration"],
              "transition-duration", "It specifies how long a transition takes."),

            Q("Which selector targets direct children?",
              ["A B", "A > B", "A + B", "A ~ B"],
              "A > B", "The child combinator selects direct children."),

            Q("Which property creates a new stacking context in some cases?",
              ["opacity", "margin", "padding", "font-size"],
              "opacity", "An opacity value below 1 creates a stacking context."),

            Q("Which function is used to define a responsive minimum and maximum size?",
              ["calc()", "clamp()", "minmax()", "scale()"],
              "clamp()", "Clamp sets a preferred value between a minimum and maximum."),

            Q("Which at-rule applies styles based on device conditions?",
              ["@keyframes", "@media", "@font-face", "@import"],
              "@media", "Media queries apply conditional styles."),

            Q("Which property changes the order of flex items?",
              ["order", "flex-direction", "align-items", "justify-content"],
              "order", "The order property changes visual flex-item ordering.")
        ]
    },


    # =================================
    # JAVASCRIPT
    # =================================

    "JavaScript": {

        "Easy": [
            Q("Which keyword declares a variable?",
              ["var", "define", "int", "string"],
              "var", "Var is a JavaScript variable declaration keyword."),

            Q("Which method displays a message in the console?",
              ["print()", "console.log()", "display()", "show()"],
              "console.log()", "Console.log writes messages to the console."),

            Q("Which symbol represents strict equality?",
              ["=", "==", "===", "!="],
              "===", "Strict equality compares value and type."),

            Q("Which keyword declares a block-scoped variable?",
              ["let", "var", "define", "dim"],
              "let", "Let declares a block-scoped variable."),

            Q("Which value represents an intentional absence of value?",
              ["undefined", "null", "false", "0"],
              "null", "Null represents an intentional absence of value."),

            Q("Which method selects an element by its ID?",
              ["getElementById()", "queryClass()", "getByName()", "selectId()"],
              "getElementById()", "This method selects an element using its ID."),

            Q("Which operator performs addition?",
              ["+", "-", "*", "/"],
              "+", "The plus operator performs addition."),

            Q("Which keyword defines a function?",
              ["function", "method", "define", "func"],
              "function", "Function declares a function."),

            Q("Which array property returns its number of elements?",
              ["size", "length", "count", "total"],
              "length", "The length property gives an array's length."),

            Q("Which method converts text to a number?",
              ["Number()", "String()", "Boolean()", "Array()"],
              "Number()", "Number converts a value to a number.")
        ],

        "Medium": [
            Q("Which method adds an element to an array's end?",
              ["push()", "pop()", "shift()", "slice()"],
              "push()", "Push adds elements to the end of an array."),

            Q("Which method converts JSON text into an object?",
              ["JSON.stringify()", "JSON.parse()", "JSON.convert()", "JSON.object()"],
              "JSON.parse()", "JSON.parse converts JSON text into a JavaScript value."),

            Q("Which keyword handles asynchronous functions?",
              ["async", "static", "private", "final"],
              "async", "Async declares an asynchronous function."),

            Q("Which method removes the last array element?",
              ["push()", "pop()", "shift()", "unshift()"],
              "pop()", "Pop removes the last element."),

            Q("Which method creates a new array containing matching elements?",
              ["map()", "filter()", "join()", "sort()"],
              "filter()", "Filter returns elements that pass a test."),

            Q("Which keyword declares a constant?",
              ["let", "var", "const", "static"],
              "const", "Const declares a block-scoped constant binding."),

            Q("Which event occurs when a user clicks an element?",
              ["change", "click", "submit", "load"],
              "click", "Click is triggered by a mouse or pointer click."),

            Q("Which method converts an object into JSON text?",
              ["JSON.parse()", "JSON.stringify()", "JSON.object()", "JSON.text()"],
              "JSON.stringify()", "Stringify converts a JavaScript value into JSON text."),

            Q("Which loop iterates over iterable values?",
              ["for...of", "for...in", "while...in", "repeat"],
              "for...of", "For...of iterates over iterable values."),

            Q("Which method finds the first matching array element?",
              ["find()", "map()", "push()", "join()"],
              "find()", "Find returns the first element that satisfies a test.")
        ],

        "Hard": [
            Q("What does a Promise represent?",
              ["A future result of an asynchronous operation", "A CSS selector", "A loop", "An HTML element"],
              "A future result of an asynchronous operation", "A Promise represents eventual completion or failure."),

            Q("Which method transforms array elements into a new array?",
              ["map()", "filter()", "find()", "join()"],
              "map()", "Map transforms each array element."),

            Q("What is a closure?",
              ["A function with access to its outer scope", "A loop", "An HTML tag", "A CSS property"],
              "A function with access to its outer scope", "Closures retain access to their lexical environment."),

            Q("Which method waits for multiple promises to fulfill or one to reject?",
              ["Promise.all()", "Promise.any()", "Promise.race()", "Promise.resolve()"],
              "Promise.all()", "Promise.all fulfills when all promises fulfill and rejects if one rejects."),

            Q("What does the spread operator look like?",
              ["...", "&&", "=>", "::"],
              "...", "Three dots represent the spread syntax."),

            Q("Which keyword creates a class?",
              ["class", "object", "struct", "newclass"],
              "class", "The class keyword defines a class."),

            Q("What does event bubbling mean?",
              ["An event travels from target toward ancestors", "An event disappears", "An event runs twice always", "An event stops immediately"],
              "An event travels from target toward ancestors", "Bubbling moves through ancestor elements."),

            Q("Which method creates a new array by flattening nested arrays?",
              ["flat()", "split()", "join()", "concatText()"],
              "flat()", "Flat creates a flattened array."),

            Q("What is the result of typeof null?",
              ["null", "object", "undefined", "boolean"],
              "object", "This is a historical JavaScript behavior."),

            Q("Which statement prevents default browser event behavior?",
              ["stopPropagation()", "preventDefault()", "cancelEvent()", "stopDefault()"],
              "preventDefault()", "PreventDefault cancels the event's default action.")
        ]
    },


    # =================================
    # JAVA
    # =================================

    "Java": {

        "Easy": [
            Q("Which keyword creates a class in Java?",
              ["class", "struct", "define", "object"],
              "class", "Class declares a Java class."),

            Q("Which method is the entry point of a Java application?",
              ["start()", "main()", "run()", "init()"],
              "main()", "Main is the standard application entry point."),

            Q("Which keyword creates an object?",
              ["new", "this", "class", "void"],
              "new", "New creates an object."),

            Q("Which data type stores whole numbers?",
              ["int", "float", "char", "boolean"],
              "int", "Int stores integer values."),

            Q("Which symbol ends a Java statement?",
              [".", ";", ":", ","],
              ";", "A semicolon terminates most Java statements."),

            Q("Which keyword is used to inherit a class?",
              ["implements", "extends", "inherits", "superclass"],
              "extends", "Extends establishes class inheritance."),

            Q("Which keyword creates a constant variable?",
              ["static", "final", "const", "fixed"],
              "final", "Final prevents reassignment of a variable."),

            Q("Which package contains the Scanner class?",
              ["java.io", "java.util", "java.lang", "java.net"],
              "java.util", "Scanner belongs to java.util."),

            Q("Which method prints a line of output?",
              ["System.out.println()", "Console.print()", "echo()", "writeLine()"],
              "System.out.println()", "It prints output followed by a new line."),

            Q("Which data type stores true or false?",
              ["int", "boolean", "char", "String"],
              "boolean", "Boolean stores true or false.")
        ],

        "Medium": [
            Q("Which concept allows one class to inherit another?",
              ["Inheritance", "Encapsulation", "Abstraction", "Overloading"],
              "Inheritance", "Inheritance enables reuse from a parent class."),

            Q("Which collection does not allow duplicate elements?",
              ["List", "Set", "ArrayList", "Vector"],
              "Set", "A Set does not contain duplicate elements."),

            Q("Which keyword prevents method overriding?",
              ["static", "final", "public", "abstract"],
              "final", "A final method cannot be overridden."),

            Q("Which keyword refers to the current object?",
              ["super", "this", "self", "current"],
              "this", "This refers to the current instance."),

            Q("Which block handles an exception?",
              ["try", "finally", "catch", "throw"],
              "catch", "Catch handles exceptions thrown from a try block."),

            Q("Which interface represents a sequence of elements?",
              ["List", "Map", "Runnable", "Serializable"],
              "List", "List represents an ordered collection."),

            Q("Which method compares string contents?",
              ["==", "equals()", "compare", "same()"],
              "equals()", "Equals compares string contents."),

            Q("Which keyword is used to implement an interface?",
              ["extends", "implements", "interface", "inherits"],
              "implements", "A class uses implements to implement interfaces."),

            Q("Which access modifier is the most restrictive?",
              ["public", "protected", "private", "default"],
              "private", "Private members are accessible within their declaring class."),

            Q("Which loop executes at least once?",
              ["for", "while", "do-while", "enhanced for"],
              "do-while", "Do-while checks its condition after execution.")
        ],

        "Hard": [
            Q("Which interface is the root of the Java collection hierarchy?",
              ["Collection", "List", "Set", "Map"],
              "Collection", "Collection is the root interface for most collection types."),

            Q("Which feature allows multiple inheritance of type in Java?",
              ["Multiple classes", "Interfaces", "Constructors", "Packages"],
              "Interfaces", "A class can implement multiple interfaces."),

            Q("What is the purpose of a generic type?",
              ["Compile-time type safety", "Faster internet", "Memory deletion", "Automatic inheritance"],
              "Compile-time type safety", "Generics improve type safety."),

            Q("Which keyword explicitly invokes a superclass constructor?",
              ["this", "super", "parent", "base"],
              "super", "Super invokes a superclass constructor."),
              Q("Which interface supports a single abstract method?",
              ["FunctionalInterface", "Runnable only", "Serializable", "Cloneable"],
              "FunctionalInterface", "A functional interface has exactly one abstract method."),

            Q("Which keyword is used to define a thread-safe synchronized method?",
              ["volatile", "synchronized", "transient", "native"],
              "synchronized", "Synchronized controls access to a method or block using a monitor."),

            Q("Which collection provides key-value mappings?",
              ["List", "Set", "Map", "Queue"],
              "Map", "Map associates keys with values."),

            Q("What does JVM stand for?",
              ["Java Variable Machine", "Java Virtual Machine", "Java Verified Module", "Java Visual Method"],
              "Java Virtual Machine", "JVM executes Java bytecode."),

            Q("Which keyword prevents a class from being subclassed?",
              ["static", "final", "private", "abstract"],
              "final", "A final class cannot be extended."),

            Q("Which exception is checked by the compiler?",
              ["NullPointerException", "IOException", "ArithmeticException", "ArrayIndexOutOfBoundsException"],
              "IOException", "IOException is a checked exception.")
        ]
    },


    # =================================
    # PYTHON
    # =================================

    "Python": {

        "Easy": [
            Q("Which function displays output?",
              ["print()", "echo()", "display()", "write()"],
              "print()", "Print displays output."),

            Q("Which symbol starts a comment?",
              ["//", "#", "/*", "--"],
              "#", "Hash starts a single-line comment."),

            Q("Which type stores True or False?",
              ["int", "str", "bool", "list"],
              "bool", "Bool stores Boolean values."),

            Q("Which keyword defines a function?",
              ["function", "def", "fun", "method"],
              "def", "Def defines a function."),

            Q("Which brackets create a list?",
              ["()", "{}", "[]", "<>"],
              "[]", "Square brackets create lists."),

            Q("Which function returns the length of a list?",
              ["count()", "length()", "len()", "size()"],
              "len()", "Len returns the number of items."),

            Q("Which keyword represents no value?",
              ["None", "null", "void", "empty"],
              "None", "None represents the absence of a value."),

            Q("Which operator performs exponentiation?",
              ["^", "**", "//", "%"],
              "**", "Double asterisk performs exponentiation."),

            Q("Which keyword is used for a conditional branch?",
              ["if", "when", "check", "case"],
              "if", "If starts a conditional statement."),

            Q("Which function converts a value to a string?",
              ["int()", "str()", "float()", "bool()"],
              "str()", "Str converts a value to a string.")
        ],

        "Medium": [
            Q("Which data structure stores key-value pairs?",
              ["List", "Tuple", "Dictionary", "Set"],
              "Dictionary", "A dictionary stores key-value pairs."),

            Q("Which keyword handles exceptions?",
              ["try", "check", "error", "catch"],
              "try", "Try starts an exception-handling block."),

            Q("Which method adds an item to a list?",
              ["append()", "add()", "insertEnd()", "push()"],
              "append()", "Append adds an item to the end of a list."),

            Q("Which collection is immutable?",
              ["List", "Dictionary", "Tuple", "Set"],
              "Tuple", "Tuples cannot be modified after creation."),

            Q("Which keyword imports a module?",
              ["include", "import", "using", "require"],
              "import", "Import loads a module."),
              Q("Which operator performs floor division?",
              ["/", "//", "%", "**"],
              "//", "Double slash performs floor division."),

            Q("Which method removes an item from a list by value?",
              ["delete()", "remove()", "popvalue()", "discard()"],
              "remove()", "Remove deletes the first matching value."),

            Q("Which built-in function returns the largest value?",
              ["max()", "top()", "largest()", "high()"],
              "max()", "Max returns the largest item."),

            Q("Which statement skips the current loop iteration?",
              ["break", "continue", "pass", "return"],
              "continue", "Continue moves to the next iteration."),

            Q("Which function generates a sequence of integers?",
              ["range()", "sequence()", "numbers()", "list()"],
              "range()", "Range generates an integer sequence.")
        ],

        "Hard": [
            Q("What does a decorator do?",
              ["Modifies or extends function behavior", "Deletes a class", "Creates a database", "Stops a loop"],
              "Modifies or extends function behavior", "Decorators wrap functions to extend behavior."),

            Q("Which method returns index-value pairs?",
              ["zip()", "enumerate()", "range()", "map()"],
              "enumerate()", "Enumerate provides index-value pairs."),

            Q("What is the purpose of __init__()?",
              ["Initialize a new object", "Destroy a program", "Import a module", "Print a variable"],
              "Initialize a new object", "Init initializes an instance."),

            Q("Which keyword creates a generator?",
              ["yield", "return", "generate", "async"],
              "yield", "Yield produces values from a generator."),

            Q("Which module supports regular expressions?",
              ["math", "re", "random", "os"],
              "re", "The re module supports regular expressions."),

            Q("What does the GIL stand for?",
              ["Global Interpreter Lock", "General Input Library", "Global Integer List", "General Interpreter Loop"],
              "Global Interpreter Lock", "GIL is the Global Interpreter Lock."),

            Q("Which method adds multiple items from an iterable to a list?",
              ["append()", "extend()", "insert()", "join()"],
              "extend()", "Extend adds elements from an iterable."),

            Q("Which keyword creates an anonymous function?",
              ["lambda", "def", "anonymous", "function"],
              "lambda", "Lambda creates a small anonymous function."),

            Q("Which statement ensures cleanup code runs?",
              ["try", "except", "finally", "raise"],
              "finally", "Finally executes during normal or exceptional exit from try."),

            Q("Which data type is immutable?",
              ["List", "Set", "Dictionary", "Tuple"],
              "Tuple", "Tuple is immutable.")
        ]
    },


    # =================================
    # C++
    # =================================

    "C++": {

        "Easy": [
            Q("Which header is commonly used for cout and cin?",
              ["iostream", "stdio.h", "string", "math.h"],
              "iostream", "Iostream provides standard input and output streams."),

            Q("Which operator is used with cout?",
              [">>", "<<", "==", "&&"],
              "<<", "Insertion operator sends data to cout."),

            Q("Which keyword declares an integer?",
              ["int", "integer", "num", "digit"],
              "int", "Int declares an integer variable."),

            Q("Which function is the usual program entry point?",
              ["start()", "main()", "run()", "begin()"],
              "main()", "Main is the usual entry point."),

            Q("Which operator is used for input with cin?",
              [">>", "<<", "=", "!="],
              ">>", "Extraction operator reads input using cin."),

            Q("Which symbol ends most C++ statements?",
              [".", ";", ":", ","],
              ";", "Semicolon terminates most statements."),

            Q("Which keyword declares a class?",
              ["object", "class", "structclass", "define"],
              "class", "Class declares a class."),

            Q("Which loop executes at least once?",
              ["for", "while", "do-while", "foreach"],
              "do-while", "Do-while checks its condition after executing."),

            Q("Which data type stores a single character?",
              ["string", "char", "int", "float"],
              "char", "Char stores a character."),

            Q("Which operator calculates remainder?",
              ["/", "*", "%", "+"],
              "%", "Modulo calculates the remainder.")
        ],

        "Medium": [
            Q("Which OOP concept combines data and functions?",
              ["Encapsulation", "Inheritance", "Polymorphism", "Recursion"],
              "Encapsulation", "Encapsulation bundles data and methods."),

            Q("Which function is called when an object is created?",
              ["Destructor", "Constructor", "Friend", "Operator"],
              "Constructor", "Constructor initializes an object."),

            Q("Which operator accesses members through a pointer?",
              [".", "->", "::", "&"],
              "->", "Arrow accesses members through a pointer."),

            Q("Which keyword declares a constant?",
              ["fixed", "const", "static", "final"],
              "const", "Const prevents modification through that variable."),

            Q("Which access specifier restricts access to the class?",
              ["public", "protected", "private", "global"],
              "private", "Private members are accessible within the class and its friends."),

            Q("Which operator allocates memory dynamically?",
              ["malloc", "new", "create", "alloc"],
              "new", "New dynamically allocates objects in C++."),

            Q("Which function releases memory allocated with new?",
              ["free", "remove", "delete", "clear"],
              "delete", "Delete releases memory allocated by new."),

            Q("Which keyword refers to the current object?",
              ["self", "this", "current", "object"],
              "this", "This points to the current object."),

            Q("Which concept allows a derived class to reuse a base class?",
              ["Inheritance", "Abstraction", "Recursion", "Compilation"],
              "Inheritance", "Inheritance enables reuse from a base class."),

            Q("Which header provides the string class?",
              ["iostream", "string", "cmath", "vector"],
              "string", "The string header provides std::string.")
        ],

        "Hard": [
            Q("Which technique allows the same function name with different parameters?",
              ["Function overloading", "Function overriding", "Recursion", "Inheritance"],
              "Function overloading", "Overloading uses the same name with different parameter lists."),

            Q("Which data structure follows LIFO?",
              ["Queue", "Stack", "Tree", "Graph"],
              "Stack", "Stack follows Last In First Out."),

            Q("Which keyword declares a pure virtual function?",
              ["virtual", "pure", "abstract", "static"],
              "virtual", "A pure virtual function uses virtual and = 0."),

            Q("Which operator is used for scope resolution?",
              [".", "->", "::", "&"],
              "::", "Scope resolution accesses names in a scope."),

            Q("Which STL container stores unique sorted keys?",
              ["vector", "map", "list", "stack"],
              "map", "Map stores unique sorted keys with associated values."),

            Q("Which feature allows runtime polymorphism?",
              ["Virtual functions", "Function templates", "Macros", "Inline functions"],
              "Virtual functions", "Virtual functions support dynamic dispatch."),

            Q("Which keyword prevents a virtual function from being overridden further?",
              ["final", "static", "const", "friend"],
              "final", "Final prevents further overriding."),

            Q("Which algorithm has average O(n log n) time complexity?",
              ["Linear search", "Bubble sort", "Merge sort", "Selection sort"],
              "Merge sort", "Merge sort runs in O(n log n) time."),

            Q("Which smart pointer provides exclusive ownership?",
              ["shared_ptr", "unique_ptr", "weak_ptr", "auto_ptr"],
              "unique_ptr", "Unique_ptr provides exclusive ownership."),

            Q("Which feature allows a function to work with different data types?",
              ["Templates", "Destructors", "Namespaces", "Friend functions"],
              "Templates", "Templates support generic programming.")
        ]
    },
    "DSA": {
    "Easy": [
        {
            "question": "What is the full form of DSA?",
            "options": [
                "Data Structure and Algorithm",
                "Data System Application",
                "Digital Structure Analysis",
                "Data Software Application"
            ],
            "answer": "Data Structure and Algorithm",
            "explanation": "DSA stands for Data Structures and Algorithms."
        },
        {
            "question": "Which data structure follows LIFO?",
            "options": ["Queue", "Stack", "Tree", "Graph"],
            "answer": "Stack",
            "explanation": "Stack follows Last In, First Out."
        },
        {
            "question": "Which data structure follows FIFO?",
            "options": ["Stack", "Tree", "Queue", "Graph"],
            "answer": "Queue",
            "explanation": "Queue follows First In, First Out."
        },
        {
            "question": "What is the index of the first element in a typical C++ array?",
            "options": ["1", "-1", "0", "2"],
            "answer": "0",
            "explanation": "C++ arrays use zero-based indexing."
        },
        {
            "question": "Which data structure stores elements in nodes connected by links?",
            "options": ["Array", "Linked List", "Stack", "Hash Table"],
            "answer": "Linked List",
            "explanation": "A linked list contains nodes connected using pointers."
        },
        {
            "question": "Which operation adds an element to a stack?",
            "options": ["Pop", "Push", "Delete", "Search"],
            "answer": "Push",
            "explanation": "Push inserts an element at the top of a stack."
        },
        {
            "question": "Which operation removes the top element from a stack?",
            "options": ["Push", "Insert", "Pop", "Peek"],
            "answer": "Pop",
            "explanation": "Pop removes the top element from a stack."
        },
        {
            "question": "Which data structure is used for hierarchical data?",
            "options": ["Queue", "Tree", "Array", "Stack"],
            "answer": "Tree",
            "explanation": "Trees represent hierarchical relationships."
        },
        {
            "question": "Which searching algorithm checks elements one by one?",
            "options": ["Binary Search", "Linear Search", "Merge Sort", "Quick Sort"],
            "answer": "Linear Search",
            "explanation": "Linear search checks each element sequentially."
        },
        {
            "question": "What is the time complexity of accessing an array element by index?",
            "options": ["O(n)", "O(log n)", "O(1)", "O(n²)"],
            "answer": "O(1)",
            "explanation": "Array elements can be accessed directly using their index."
        }
    ],

    "Medium": [
        {
            "question": "What is the time complexity of binary search on a sorted array?",
            "options": ["O(n)", "O(log n)", "O(n²)", "O(1)"],
            "answer": "O(log n)",
            "explanation": "Binary search halves the search space at each step."
        },
        {
            "question": "Which data structure is commonly used in BFS?",
            "options": ["Stack", "Queue", "Array only", "Heap"],
            "answer": "Queue",
            "explanation": "BFS uses a queue to process vertices level by level."
        },
        {
            "question": "Which data structure is commonly used in DFS?",
            "options": ["Queue", "Stack", "Priority Queue", "Hash Table"],
            "answer": "Stack",
            "explanation": "DFS uses a stack or recursion to explore deeper vertices."
        },
        {
            "question": "What is the average time complexity of Quick Sort?",
            "options": ["O(n)", "O(n log n)", "O(n²)", "O(log n)"],
            "answer": "O(n log n)",
            "explanation": "Quick Sort has average time complexity O(n log n)."
        },
        {
            "question": "Which traversal visits the root between the left and right subtrees?",
            "options": ["Preorder", "Inorder", "Postorder", "Level order"],
            "answer": "Inorder",
            "explanation": "Inorder traversal follows Left, Root, Right."
        },
        {
            "question": "What is the worst-case time complexity of searching in an unbalanced BST?",
            "options": ["O(1)", "O(log n)", "O(n)", "O(n log n)"],
            "answer": "O(n)",
            "explanation": "An unbalanced BST can become similar to a linked list."
        },
        {
            "question": "Which sorting algorithm uses merging of subarrays?",
            "options": ["Bubble Sort", "Selection Sort", "Merge Sort", "Insertion Sort"],
            "answer": "Merge Sort",
            "explanation": "Merge Sort divides arrays and merges sorted subarrays."
        },
        {
            "question": "Which data structure is used to implement recursion internally?",
            "options": ["Queue", "Stack", "Graph", "Heap"],
            "answer": "Stack",
            "explanation": "Function calls are managed using the call stack."
        },
        {
            "question": "What is the time complexity of inserting an element at the beginning of a singly linked list?",
            "options": ["O(1)", "O(n)", "O(log n)", "O(n²)"],
            "answer": "O(1)",
            "explanation": "Only the new node's next pointer and head pointer need updating."
        },
        {
            "question": "Which data structure is commonly used to implement a priority queue?",
            "options": ["Heap", "Stack", "Linked List only", "Graph"],
            "answer": "Heap",
            "explanation": "A heap supports efficient priority-based insertion and removal."
        }
    ],
    
    "Hard": [
        {
            "question": "What is the worst-case time complexity of Quick Sort?",
            "options": ["O(n log n)", "O(n)", "O(n²)", "O(log n)"],
            "answer": "O(n²)",
            "explanation": "Poor pivot choices can create highly unbalanced partitions."
        },
        {
            "question": "Which algorithm finds the shortest paths from a source in a graph with non-negative edge weights?",
            "options": ["Prim's", "Kruskal's", "Dijkstra's", "DFS"],
            "answer": "Dijkstra's",
            "explanation": "Dijkstra's algorithm finds shortest paths when edge weights are non-negative."
        },
        {
            "question": "Which algorithm is used to find a minimum spanning tree?",
            "options": ["Binary Search", "Kruskal's", "BFS", "KMP"],
            "answer": "Kruskal's",
            "explanation": "Kruskal's algorithm builds a minimum spanning tree by selecting edges in increasing weight order."
        },
        {
            "question": "What is the worst-case search complexity in a balanced BST?",
            "options": ["O(n)", "O(log n)", "O(1)", "O(n²)"],
            "answer": "O(log n)",
            "explanation": "A balanced BST maintains logarithmic height."
        },
        {
            "question": "Which technique solves problems by combining results of overlapping subproblems?",
            "options": ["Greedy", "Dynamic Programming", "Linear Search", "Backtracking only"],
            "answer": "Dynamic Programming",
            "explanation": "Dynamic programming stores solutions to overlapping subproblems."
        },
        {
            "question": "Which data structure is commonly used in the Union-Find algorithm?",
            "options": ["Disjoint Set", "Queue", "Stack", "Binary Search Tree"],
            "answer": "Disjoint Set",
            "explanation": "Disjoint Set Union manages groups using find and union operations."
        },
        {
            "question": "What is the time complexity of building a binary heap from an unsorted array?",
            "options": ["O(n)", "O(n log n)", "O(log n)", "O(n²)"],
            "answer": "O(n)",
            "explanation": "Bottom-up heap construction takes linear time."
        },
        {
            "question": "Which algorithm is suitable for detecting negative weight cycles in a graph?",
            "options": ["Dijkstra's", "Bellman-Ford", "Binary Search", "Prim's"],
            "answer": "Bellman-Ford",
            "explanation": "Bellman-Ford can detect negative weight cycles reachable from the source."
        },
        {
            "question": "What is the worst-case time complexity of inserting into a hash table?",
            "options": ["O(1)", "O(log n)", "O(n)", "O(n log n)"],
            "answer": "O(n)",
            "explanation": "In the worst case, many keys may collide and require linear-time handling."
        },
        {
            "question": "Which traversal of a BST produces values in ascending order?",
            "options": ["Preorder", "Postorder", "Inorder", "Level order"],
            "answer": "Inorder",
            "explanation": "Inorder traversal of a BST visits keys in sorted ascending order."
        }
    ]
    },
    "Computer Networks": {

        "Easy": [
            Q("What is a computer network?",
              ["A collection of connected computers", "A programming language", "An operating system", "A database"],
              "A collection of connected computers",
              "A computer network connects devices to share information and resources."),

            Q("What does LAN stand for?",
              ["Local Area Network", "Large Access Network", "Long Area Network", "Logical Area Network"],
              "Local Area Network",
              "LAN connects devices within a limited geographical area."),

            Q("Which device connects different networks?",
              ["Hub", "Router", "Repeater", "Keyboard"],
              "Router",
              "A router forwards data packets between different networks."),

            Q("How many layers are present in the OSI model?",
              ["4", "5", "7", "8"],
              "7",
              "The OSI model consists of seven layers."),

            Q("Which protocol is used to access web pages?",
              ["HTTP", "FTP", "SMTP", "SSH"],
              "HTTP",
              "HTTP is used for communication between web browsers and web servers."),

            Q("What does IP stand for?",
              ["Internet Protocol", "Internal Program", "Information Process", "Internet Provider"],
              "Internet Protocol",
              "IP stands for Internet Protocol and provides addressing for network communication."),

            Q("Which device connects multiple devices within a LAN?",
              ["Switch", "Modem", "Printer", "Scanner"],
              "Switch",
              "A network switch connects devices within a local area network."),

            Q("Which topology connects all devices to a central device?",
              ["Bus", "Ring", "Star", "Mesh"],
              "Star",
              "Star topology connects every device to a central hub or switch."),

            Q("What does Wi-Fi provide?",
              ["Wireless network connectivity", "Wired printing", "Data compression", "File encryption only"],
              "Wireless network connectivity",
              "Wi-Fi allows devices to communicate over a wireless network."),

            Q("Which protocol is commonly used to send emails?",
              ["FTP", "SMTP", "HTTP", "DNS"],
              "SMTP",
              "SMTP is used to send email messages between mail clients and servers.")
        ],

        "Medium": [
            Q("Which OSI layer is responsible for routing?",
              ["Physical", "Data Link", "Network", "Application"],
              "Network",
              "The Network layer handles logical addressing and routing."),

            Q("What is the main function of DNS?",
              ["Encrypt data", "Translate domain names into IP addresses", "Transfer files", "Assign MAC addresses"],
              "Translate domain names into IP addresses",
              "DNS resolves human-readable domain names into IP addresses."),

            Q("Which protocol provides reliable data transmission?",
              ["UDP", "TCP", "IP", "ARP"],
              "TCP",
              "TCP provides reliable, ordered delivery using acknowledgements and retransmissions."),

            Q("What is the default port number of HTTP?",
              ["21", "25", "80", "443"],
              "80",
              "HTTP commonly uses port 80."),

            Q("What is the default port number of HTTPS?",
              ["53", "110", "443", "8080"],
              "443",
              "HTTPS commonly uses port 443 for secure web communication."),

            Q("Which protocol automatically assigns IP addresses to devices?",
              ["DNS", "DHCP", "FTP", "SMTP"],
              "DHCP",
              "DHCP automatically provides network configuration, including IP addresses."),

            Q("What is the main purpose of ARP?",
              ["Find MAC address from an IPv4 address", "Encrypt network traffic", "Send emails", "Assign domain names"],
              "Find MAC address from an IPv4 address",
              "ARP resolves an IPv4 address to a device's MAC address on a local network."),

            Q("Which layer of the OSI model is responsible for end-to-end communication?",
              ["Transport", "Physical", "Data Link", "Presentation"],
              "Transport",
              "The Transport layer provides end-to-end communication between applications."),

            Q("Which protocol is connectionless?",
              ["TCP", "UDP", "HTTPS", "FTP"],
              "UDP",
              "UDP sends datagrams without establishing a connection."),

            Q("What is the length of an IPv4 address?",
              ["16 bits", "32 bits", "64 bits", "128 bits"],
              "32 bits",
              "An IPv4 address contains 32 bits.")
        ],

        "Hard": [
            Q("Which IPv6 address length is correct?",
              ["32 bits", "64 bits", "128 bits", "256 bits"],
              "128 bits",
              "IPv6 uses 128-bit addresses."),

            Q("Which routing protocol uses hop count as its metric?",
              ["OSPF", "RIP", "BGP", "EIGRP"],
              "RIP",
              "RIP uses hop count to determine the route metric."),

            Q("Which algorithm is commonly used by OSPF?",
              ["Dijkstra's shortest path algorithm", "Bellman-Ford only", "Binary Search", "Merge Sort"],
              "Dijkstra's shortest path algorithm",
              "OSPF uses Dijkstra's Shortest Path First algorithm."),

            Q("What is the purpose of subnetting?",
              ["Divide a network into smaller networks", "Increase monitor resolution", "Compress files", "Encrypt passwords"],
              "Divide a network into smaller networks",
              "Subnetting divides a larger IP network into smaller logical networks."),

            Q("Which protocol is used to securely access a remote computer through a command line?",
              ["Telnet", "SSH", "HTTP", "POP3"],
              "SSH",
              "SSH provides encrypted remote command-line access."),

            Q("Which transport-layer protocol is used by DNS queries in common cases?",
              ["TCP only", "UDP", "ICMP", "ARP"],
              "UDP",
              "DNS commonly uses UDP for standard queries, although TCP is also used in specific situations."),

            Q("What does NAT primarily do?",
              ["Translate IP addresses", "Encrypt files", "Detect viruses", "Create domain names"],
              "Translate IP addresses",
              "Network Address Translation modifies IP address information as packets pass through a router."),

            Q("Which protocol is used to report network errors and diagnostic information?",
              ["ICMP", "FTP", "SMTP", "DHCP"],
              "ICMP",
              "ICMP communicates error messages and diagnostic information in IP networks."),

            Q("Which OSI layer is responsible for encryption and data format translation?",
              ["Session", "Presentation", "Network", "Physical"],
              "Presentation",
              "The Presentation layer handles data representation, translation and encryption functions."),

            Q("What is the main purpose of the three-way handshake in TCP?",
              ["Establish a TCP connection", "Assign an IP address", "Resolve a domain name", "Encrypt a file"],
              "Establish a TCP connection",
              "TCP uses a three-way handshake to establish a connection between two endpoints.")
        ]
    },


}


# --------------------------------
# DATABASE FUNCTIONS
# --------------------------------

def get_db_connection():

    # Use Neon PostgreSQL when DATABASE_URL is available
    if DATABASE_URL:
        conn = psycopg.connect(
            DATABASE_URL,
            row_factory=dict_row,
            sslmode="require"
        )
        return conn

    # Otherwise use local SQLite
    os.makedirs(os.path.dirname(DATABASE) or ".", exist_ok=True)

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    return conn


def execute_query(conn, query, params=()):

    if DATABASE_URL:
        query = query.replace("?", "%s")

    return conn.execute(query, params)


def init_db():

    conn = get_db_connection()

    try:

        if DATABASE_URL:

            # NEON POSTGRESQL

            conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS quiz_history (
                    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
                    topic TEXT NOT NULL,
                    difficulty TEXT NOT NULL,
                    score INTEGER NOT NULL,
                    total INTEGER NOT NULL,
                    percentage DOUBLE PRECISION NOT NULL,
                    completed_at TEXT NOT NULL,
                    user_id BIGINT
                )
            """)

            columns = conn.execute("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_schema = current_schema()
                AND table_name = 'quiz_history'
            """).fetchall()

            column_names = [column["column_name"] for column in columns]

            if "user_id" not in column_names:
                conn.execute("""
                    ALTER TABLE quiz_history
                    ADD COLUMN user_id BIGINT
                """)

        else:

            # LOCAL SQLITE

            conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS quiz_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    topic TEXT NOT NULL,
                    difficulty TEXT NOT NULL,
                    score INTEGER NOT NULL,
                    total INTEGER NOT NULL,
                    percentage REAL NOT NULL,
                    completed_at TEXT NOT NULL,
                    user_id INTEGER
                )
            """)

            columns = conn.execute(
                "PRAGMA table_info(quiz_history)"
            ).fetchall()

            column_names = [column["name"] for column in columns]

            if "user_id" not in column_names:
                conn.execute("""
                    ALTER TABLE quiz_history
                    ADD COLUMN user_id INTEGER
                """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_quiz_user
            ON quiz_history(user_id)
        """)

        conn.commit()

        all_users = conn.execute(
            "SELECT id, name, email FROM users"
        ).fetchall()

        print("\nREGISTERED USERS:")

        for user in all_users:
            print(user["id"], user["name"], user["email"])

    finally:
        conn.close()
        

# --------------------------------
# LOGIN REQUIRED DECORATOR
# --------------------------------

def login_required(func):

    @wraps(func)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            return redirect("/login")

        return func(*args, **kwargs)

    return wrapper
        
# --------------------------------
# HOME
# --------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# --------------------------------
# GENERATE QUIZ
# --------------------------------

@app.route("/generate_quiz", methods=["POST"])
@login_required
def generate_quiz():

    data = request.get_json(silent=True) or {}

    topic = str(data.get("topic", "")).strip()

    if not topic:
        return jsonify({
            "error": "Please enter a quiz topic."
        }), 400

    if len(topic) > 100:
        return jsonify({
            "error": "Topic must not exceed 100 characters."
        }), 400

    difficulty = str(data.get("difficulty", "Easy")).strip()

    raw_number = data.get("number", 5)

    if isinstance(raw_number, bool):
        return jsonify({"error": "Invalid question count"}), 400

    try:
        number = int(raw_number)

        if str(raw_number).strip() != str(number):
            raise ValueError

    except (TypeError, ValueError):
        return jsonify({
            "error": "Question count must be a whole number."
        }), 400

    topic_key = next(
        (key for key in quiz_questions if key.lower() == topic.lower()),
        None
    )

    if topic_key is None:
        return jsonify({
            "error": "Please select a valid topic."
        }), 400

    if difficulty not in ["Easy", "Medium", "Hard"]:
        return jsonify({"error": "Invalid difficulty"}), 400

    if number < 1 or number > 10:
        return jsonify({
            "error": "Choose between 1 and 10 questions"
        }), 400

    available = quiz_questions[topic_key][difficulty]

    if not available:
        return jsonify({
            "error": "No questions available for this selection."
        }), 400

    selected_questions = random.sample(
        available,
        min(number, len(available))
    )

    session["current_quiz"] = selected_questions
    session["current_topic"] = topic_key
    session["current_difficulty"] = difficulty

    questions_for_user = []

    for q in selected_questions:
        questions_for_user.append({
            "question": q["question"],
            "options": q["options"]
        })

    return jsonify({
        "topic": topic_key,
        "difficulty": difficulty,
        "questions": questions_for_user
    })
   # CLEAR QUIZ SESSION

    session.pop("current_quiz", None)
    session.pop("current_topic", None)
    session.pop("current_difficulty", None)

    return jsonify({
        "score": score,
        "total": total,
        "percentage": percentage,
        "next_difficulty": next_difficulty,
        "results": results
    })
# --------------------------------
# HOME
# --------------------------------

# --------------------------------
# SUBMIT QUIZ
# --------------------------------

@app.route("/submit_quiz", methods=["POST"])
@login_required
def submit_quiz():

    current_quiz = session.get("current_quiz")

    if not current_quiz:
        return jsonify({
            "error": "No active quiz found"
        }), 400

    data = request.get_json(silent=True) or {}
    answers = data.get("answers", [])

    if not isinstance(answers, list):
        return jsonify({
            "error": "Invalid answers format"
        }), 400

    score = 0
    total = len(current_quiz)
    results = []

    for index, question in enumerate(current_quiz):

        selected_answer = (
            answers[index]
            if index < len(answers)
            else None
        )

        correct_answer = question["answer"]
        is_correct = selected_answer == correct_answer

        if is_correct:
            score += 1

        results.append({
            "question": question["question"],
            "selected": selected_answer,
            "correct": correct_answer,
            "is_correct": is_correct,
            "explanation": question.get(
                "explanation",
                "Explanation is not available for this question yet."
            )
        })

    percentage = round(
        (score / total) * 100, 2
    ) if total else 0

    topic = session.get("current_topic")
    difficulty = session.get("current_difficulty")

    # ADAPTIVE DIFFICULTY

    if percentage >= 80:

        next_difficulty = {
            "Easy": "Medium",
            "Medium": "Hard",
            "Hard": "Hard"
        }[difficulty]

    elif percentage < 40:

        next_difficulty = {
            "Easy": "Easy",
            "Medium": "Easy",
            "Hard": "Medium"
        }[difficulty]

    else:
        next_difficulty = difficulty

    # SAVE USER-SPECIFIC QUIZ HISTORY

    user_id = session["user_id"]

    conn = get_db_connection()

    try:

        execute_query(conn, """
            INSERT INTO quiz_history
            (topic, difficulty, score, total,
             percentage, completed_at, user_id)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            topic,
            difficulty,
            score,
            total,
            percentage,
            datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%Y-%m-%d %H:%M:%S"),
            user_id
        ))

        conn.commit()

    finally:
        conn.close()

    # CLEAR QUIZ SESSION

    session.pop("current_quiz", None)
    session.pop("current_topic", None)
    session.pop("current_difficulty", None)

    return jsonify({
        "score": score,
        "total": total,
        "percentage": percentage,
        "next_difficulty": next_difficulty,
        "results": results
    })


# --------------------------------
# QUIZ HISTORY
# --------------------------------

@app.route("/quiz_history")
@app.route("/history")
@login_required
def quiz_history():

    user_id = session["user_id"]

    conn = get_db_connection()

    try:
        history = execute_query(conn, """
            SELECT * FROM quiz_history
            WHERE user_id = ?
            ORDER BY id DESC
        """, (user_id,)).fetchall()

    finally:
        conn.close()

    return render_template(
        "history.html",
        history=history
    )
# --------------------------------
# DASHBOARD
# --------------------------------

# --------------------------------
# ANALYTICS
# --------------------------------
@app.route("/analytics")
@login_required
def analytics():

    user_id = session["user_id"]

    conn = get_db_connection()

    score_data = execute_query(conn, """
        SELECT percentage, completed_at
        FROM quiz_history
        WHERE user_id = ?
        ORDER BY id ASC
    """, (user_id,)).fetchall()

    difficulty_data = execute_query(conn, """
        SELECT difficulty, AVG(percentage) AS average_percentage
        FROM quiz_history
        WHERE user_id = ?
        GROUP BY difficulty
    """, (user_id,)).fetchall()

    topic_data = execute_query(conn, """
        SELECT topic, AVG(percentage) AS average_percentage
        FROM quiz_history
        WHERE user_id = ?
        GROUP BY topic
    """, (user_id,)).fetchall()

    conn.close()

    return render_template(
        "analytics.html",
        score_data=score_data,
        difficulty_data=difficulty_data,
        topic_data=topic_data
    )
# --------------------------------
# INITIALIZE DATABASE AND RUN
# --------------------------------
@app.route("/register", methods=["GET", "POST"])
def register():

    message = ""

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        # NAME VALIDATION
        if not name:
            message = "Please enter your name."

        elif len(name) > 50:
            message = "Name must not exceed 50 characters."

        # EMAIL VALIDATION
        elif not email:
            message = "Please enter your email."

        elif len(email) > 254:
            message = "Email is too long."

        elif not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+",
            email
        ):
            message = "Please enter a valid email address."

        # PASSWORD VALIDATION
        elif len(password) < 8:
            message = "Password must contain at least 8 characters."

        elif len(password) > 128:
            message = "Password must not exceed 128 characters."

        elif password != confirm_password:
            message = "Passwords do not match!"

        else:

            conn = get_db_connection()

            existing_user = execute_query(conn, 
                "SELECT id FROM users WHERE email = ?",
                (email,)
            ).fetchone()

            if existing_user:

                message = "Email is already registered."

            else:

                hashed_password = generate_password_hash(password)

                execute_query(conn, """
                    INSERT INTO users (name, email, password)
                    VALUES (?, ?, ?)
                """, (name, email, hashed_password))

                conn.commit()

                message = "Registration successful!"

            conn.close()

    return render_template(
        "register.html",
        message=message
    )
# --------------------------------
# LOGIN
# --------------------------------

@app.route("/login", methods=["GET", "POST"])
@limiter.limit("10 per minute")
def login():

    message = ""

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        conn = get_db_connection()

        try:
            user = execute_query(
                conn,
                "SELECT * FROM users WHERE email = ?",
                (email,)
            ).fetchone()

        finally:
            conn.close()

        if user and check_password_hash(user["password"], password):

            session.clear()

            session["user_id"] = user["id"]
            session["user_name"] = user["name"]

            return redirect("/")

        else:
            message = "Invalid email or password."

    return render_template(
        "login.html",
        message=message
    )


# --------------------------------
# FORGOT PASSWORD
# --------------------------------

@app.route("/forgot_password", methods=["GET", "POST"])
def forgot_password():

    message = ""

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()

        conn = get_db_connection()

        try:
            user = execute_query(
                conn,
                "SELECT id FROM users WHERE email = ?",
                (email,)
            ).fetchone()

        finally:
            conn.close()

        if user:

            try:
                token = serializer.dumps(
                    email,
                    salt="password-reset-salt"
                )

                reset_link = url_for(
                    "reset_password",
                    token=token,
                    _external=True
                )

                send_reset_email(email, reset_link)

            except Exception:
                app.logger.exception(
                    "Password reset email failed"
                )

        message = (
            "If an account exists with that email, "
            "a password reset link will be sent."
        )

    return render_template(
        "forgot_password.html",
        message=message
    )
# --------------------------------
# RESET PASSWORD
# --------------------------------
# --------------------------------
# RESET PASSWORD
# --------------------------------




# --------------------------------
# DASHBOARD
# --------------------------------

@app.route("/dashboard")
@login_required
def dashboard():

    user_id = session["user_id"]
    conn = get_db_connection()

    try:

        # TOTAL QUIZZES

        total_quizzes = execute_query(conn, """
            SELECT COUNT(*) AS total_quizzes
            FROM quiz_history
            WHERE user_id = ?
        """, (user_id,)).fetchone()["total_quizzes"]

        # AVERAGE PERCENTAGE

        average_percentage = execute_query(conn, """
            SELECT AVG(percentage) AS average_percentage
            FROM quiz_history
            WHERE user_id = ?
        """, (user_id,)).fetchone()["average_percentage"]

        # HIGHEST PERCENTAGE

        highest_percentage = execute_query(conn, """
            SELECT MAX(percentage) AS highest_percentage
            FROM quiz_history
            WHERE user_id = ?
        """, (user_id,)).fetchone()["highest_percentage"]

        # RECENT ATTEMPTS

        recent_attempts = execute_query(conn, """
            SELECT * FROM quiz_history
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT 5
        """, (user_id,)).fetchall()

    finally:
        conn.close()

    average_percentage = round(average_percentage or 0, 2)
    highest_percentage = round(highest_percentage or 0, 2)

    return render_template(
        "dashboard.html",
        total_quizzes=total_quizzes,
        average_percentage=average_percentage,
        highest_percentage=highest_percentage,
        recent_attempts=recent_attempts
    )

# --------------------------------
# RESET PASSWORD
# --------------------------------

@app.route("/reset_password/<token>", methods=["GET", "POST"])
def reset_password(token):

    message = ""

    try:
        email = serializer.loads(
            token,
            salt="password-reset-salt",
            max_age=1800
        )

    except SignatureExpired:
        return render_template(
            "reset_password.html",
            message="This reset link has expired. Please request a new one."
        )

    except BadSignature:
        return render_template(
            "reset_password.html",
            message="Invalid reset link. Please request a new one."
        )

    if request.method == "POST":
        print("DEBUG: FORGOT PASSWORD POST STARTED")

        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if len(password) < 8:
            message = "Password must contain at least 8 characters."
        elif len(password) > 128:
            message = "Password must not exceed 128 characters."

        elif password != confirm_password:
            message = "Passwords do not match."

        else:

            conn = get_db_connection()

            execute_query(conn, 
                "UPDATE users SET password = ? WHERE email = ?",
                (generate_password_hash(password), email)
            )

            conn.commit()
            conn.close()

            return render_template(
                "login.html",
                message="Password updated successfully. Please log in."
            )

    return render_template(
        "reset_password.html",
        message=message
    )
# --------------------------------
# LOGOUT
# --------------------------------

@app.route("/logout", methods=["POST"])
@login_required
def logout():

    session.clear()

    return redirect("/login")

# --------------------------------
# LOGIN REQUIRED
# --------------------------------
# INITIALIZE DATABASE
init_db()

# START FLASK
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)