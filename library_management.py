import sqlite3
import datetime

class Library:
    def __init__(self):
        self.conn = sqlite3.connect('library.db')
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self):
        # Create books table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS books (
                book_id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                quantity INTEGER NOT NULL
            )
        ''')
        # Create students table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL
            )
        ''')
        # Create issued_books table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS issued_books (
                issue_id INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id INTEGER NOT NULL,
                student_id INTEGER NOT NULL,
                issue_date TEXT NOT NULL,
                FOREIGN KEY (book_id) REFERENCES books (book_id),
                FOREIGN KEY (student_id) REFERENCES students (student_id)
            )
        ''')
        self.conn.commit()

    def add_book(self):
        try:
            book_id = int(input("Enter book ID: "))
            title = input("Enter book title: ").strip()
            author = input("Enter author name: ").strip()
            quantity = int(input("Enter quantity: "))
            if quantity < 0:
                print("Quantity cannot be negative.")
                return
            self.cursor.execute("INSERT INTO books (book_id, title, author, quantity) VALUES (?, ?, ?, ?)",
                                (book_id, title, author, quantity))
            self.conn.commit()
            print("Book added successfully.")
        except ValueError:
            print("Invalid input. Please enter valid data.")
        except sqlite3.IntegrityError:
            print("Book ID already exists.")

    def view_books(self):
        self.cursor.execute("SELECT * FROM books")
        books = self.cursor.fetchall()
        if not books:
            print("No books available.")
            return
        print("Books in library:")
        print("ID\tTitle\t\tAuthor\t\tQuantity")
        print("-" * 50)
        for book in books:
            print(f"{book[0]}\t{book[1]}\t\t{book[2]}\t\t{book[3]}")

    def delete_book(self):
        try:
            book_id = int(input("Enter book ID to delete: "))
            self.cursor.execute("DELETE FROM books WHERE book_id = ?", (book_id,))
            if self.cursor.rowcount == 0:
                print("Book not found.")
            else:
                self.conn.commit()
                print("Book deleted successfully.")
        except ValueError:
            print("Invalid book ID.")

    def add_student(self):
        try:
            student_id = int(input("Enter student ID: "))
            name = input("Enter student name: ").strip()
            self.cursor.execute("INSERT INTO students (student_id, name) VALUES (?, ?)", (student_id, name))
            self.conn.commit()
            print("Student added successfully.")
        except ValueError:
            print("Invalid input. Please enter valid data.")
        except sqlite3.IntegrityError:
            print("Student ID already exists.")

    def view_students(self):
        self.cursor.execute("SELECT * FROM students")
        students = self.cursor.fetchall()
        if not students:
            print("No students registered.")
            return
        print("Registered students:")
        print("ID\tName")
        print("-" * 20)
        for student in students:
            print(f"{student[0]}\t{student[1]}")

    def issue_book(self):
        try:
            book_id = int(input("Enter book ID to issue: "))
            student_id = int(input("Enter student ID: "))
            # Check if book exists and has quantity > 0
            self.cursor.execute("SELECT quantity FROM books WHERE book_id = ?", (book_id,))
            result = self.cursor.fetchone()
            if not result or result[0] <= 0:
                print("Book not available or out of stock.")
                return
            # Check if student exists
            self.cursor.execute("SELECT name FROM students WHERE student_id = ?", (student_id,))
            if not self.cursor.fetchone():
                print("Student not found.")
                return
            # Check if book already issued to this student
            self.cursor.execute("SELECT * FROM issued_books WHERE book_id = ? AND student_id = ?", (book_id, student_id))
            if self.cursor.fetchone():
                print("This book is already issued to this student.")
                return
            # Issue the book
            issue_date = datetime.date.today().isoformat()
            self.cursor.execute("INSERT INTO issued_books (book_id, student_id, issue_date) VALUES (?, ?, ?)",
                                (book_id, student_id, issue_date))
            self.cursor.execute("UPDATE books SET quantity = quantity - 1 WHERE book_id = ?", (book_id,))
            self.conn.commit()
            print("Book issued successfully.")
        except ValueError:
            print("Invalid input. Please enter valid IDs.")

    def return_book(self):
        try:
            book_id = int(input("Enter book ID to return: "))
            student_id = int(input("Enter student ID: "))
            # Check if the book is issued to this student
            self.cursor.execute("SELECT issue_id FROM issued_books WHERE book_id = ? AND student_id = ?", (book_id, student_id))
            result = self.cursor.fetchone()
            if not result:
                print("No such issued book found for this student.")
                return
            # Return the book
            self.cursor.execute("DELETE FROM issued_books WHERE book_id = ? AND student_id = ?", (book_id, student_id))
            self.cursor.execute("UPDATE books SET quantity = quantity + 1 WHERE book_id = ?", (book_id,))
            self.conn.commit()
            print("Book returned successfully.")
        except ValueError:
            print("Invalid input. Please enter valid IDs.")

    def close(self):
        self.conn.close()

def display_menu():
    print("\nLibrary Management System")
    print("1. Add Book")
    print("2. View Books")
    print("3. Delete Book")
    print("4. Add Student")
    print("5. View Students")
    print("6. Issue Book")
    print("7. Return Book")
    print("8. Exit")

def main():
    lib = Library()
    while True:
        display_menu()
        try:
            choice = int(input("Enter your choice: "))
            if choice == 1:
                lib.add_book()
            elif choice == 2:
                lib.view_books()
            elif choice == 3:
                lib.delete_book()
            elif choice == 4:
                lib.add_student()
            elif choice == 5:
                lib.view_students()
            elif choice == 6:
                lib.issue_book()
            elif choice == 7:
                lib.return_book()
            elif choice == 8:
                lib.close()
                print("Exiting the system.")
                break
            else:
                print("Invalid choice. Please select a number between 1 and 8.")
        except ValueError:
            print("Invalid input. Please enter a number.")

if __name__ == "__main__":
    main()












    