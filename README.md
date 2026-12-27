Adaptive AI Quiz Generator



A web-based adaptive quiz application built using Python, Flask, JavaScript, and SQLite.



About the Project



The Adaptive AI Quiz Generator is a web application that helps users improve their technical knowledge through interactive quizzes.



Users can select topics, choose difficulty levels, customize the number of questions, and track their learning progress.



The application currently uses a locally stored question bank and an adaptive difficulty mechanism that adjusts quiz difficulty according to the user's performance.



Technologies Used



\- Python

\- Flask

\- HTML5

\- CSS3

\- JavaScript

\- SQLite

\- Chart.js

\- Git and GitHub



Features



User Authentication



\- User registration and login

\- Password hashing

\- Password reset functionality

\- User-specific quiz history

\- Secure logout



Quiz Management



\- Multiple technical quiz topics

\- Easy, Medium, and Hard difficulty levels

\- Customizable question count

\- Automatic score calculation

\- Correct answers and explanations



Adaptive Learning



\- Difficulty increases when performance is strong.

\- Difficulty decreases when performance is low.

\- Helps users gradually improve their knowledge.



Dashboard and Analytics



\- Total quizzes completed

\- Average quiz percentage

\- Highest quiz percentage

\- Recent quiz attempts

\- Performance charts using Chart.js

\- Individual quiz history



Security



\- CSRF protection

\- Login rate limiting

\- Password hashing

\- Input validation

\- SQL injection protection through parameterized queries

\- Session management



Supported Quiz Topics



\- HTML

\- CSS

\- JavaScript

\- Java

\- Python

\- C++

\- Data Structures and Algorithms (DSA)

\- Computer Networks



How to Run the Project



1\. Install Python



Install Python on your computer.



2\. Clone the Repository



git clone YOUR\_GITHUB\_REPOSITORY\_URL



3\. Open the Project Folder



cd project-ai



4\. Create a Virtual Environment



python -m venv venv



5\. Activate the Virtual Environment



Windows PowerShell:



.\\venv\\Scripts\\Activate.ps1



6\. Install Dependencies



python -m pip install -r requirements.txt



7\. Configure Environment Variables



Create a ".env" file and configure the required environment variables, including a secure "SECRET\_KEY".



Never upload your ".env" file to GitHub.



8\. Run the Application



python app.py



9\. Open in Browser



Visit:



http://127.0.0.1:5000



Project Purpose



This project demonstrates practical knowledge of:



\- Python programming

\- Flask web development

\- Database management using SQLite

\- User authentication and authorization

\- Frontend and backend validation

\- Secure web application development

\- Data visualization

\- Adaptive learning logic



Future Enhancements



\- AI-powered question generation

\- More quiz topics and questions

\- Advanced performance analysis

\- Improved user interface

\- Cloud deployment



Developer



Developed as an MCA academic and portfolio project.

