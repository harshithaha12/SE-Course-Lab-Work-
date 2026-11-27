# Lab 5: Static Code Analysis — Reflection

## 1. What is static code analysis, and why is it useful?

Static code analysis is the process of examining source code without executing the program to identify potential bugs, security vulnerabilities, and coding style issues. In this lab, I used static code analysis tools to examine my Insurance Premium Calculator program. It helped me identify problems in the code and improve its security, readability, reliability, and maintainability before submission.

## 2. What did you learn from Pylint, Bandit, and Flake8?

I learned that each tool focuses on a different aspect of code quality. Pylint helped me identify code quality issues, naming problems, and areas where the code could be improved. Bandit helped me identify potentially insecure coding practices, such as unsafe archive extraction and security issues related to HTTPS connections. Flake8 helped me identify formatting problems and violations of Python coding conventions. Using all three tools gave me a better understanding of how to write clean, secure, and maintainable Python code.

## 3. What were some important issues you found, and how did you fix them?

During this lab, I worked on several issues in my Insurance Premium Calculator. I improved archive extraction by validating file paths, rejecting unsafe archive members, and limiting the number and total size of archive entries. I restored standard HTTPS certificate verification and changed the authorisation token configuration to use an environment variable instead of storing the secret directly in the source code.

I also used `defusedxml` to handle untrusted XML more safely, improved file handling by using a context manager, and used Python's `secrets` module to generate policy numbers. In addition, I improved function naming, formatting, and other code quality issues. After making these changes, I ran the program and executed the analysis tools again to verify the results.

## 4. What challenges did you face, and how did static code analysis improve the program?

One of the main challenges was understanding the warnings reported by each tool and deciding how to fix them without affecting the program's functionality. Some issues required more than formatting changes because they involved security and input validation. I had to review the relevant functions, make the necessary corrections, and run the program again to check that it still worked correctly.

After the changes, Pylint gave the program a score of 10.00/10, Bandit reported no remaining issues, and Flake8 reported no remaining violations. This lab helped me understand that a program should not only produce the expected output but should also follow good coding practices and handle potentially unsafe inputs carefully. I learned that static code analysis is an important part of improving software quality and security.
