"""
Library Book Inventory Manager
- Book & Library classes (OOP)
- Add / search (title or author) / issue / return
- JSON persistence, reload on startup
- Simple reports (total books, issued count)
"""

import json
import os


class Book:
    def __init__(self, book_id, title, author, is_issued=False):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.is_issued = is_issued

    def to_dict(self):
        return {
            "book_id": self.book_id,
            "title": self.title,
            "author": self.author,
            "is_issued": self.is_issued,
        }

    @staticmethod
    def from_dict(data):
        return Book(data["book_id"], data["title"], data["author"], data["is_issued"])

    def __str__(self):
        status = "Issued" if self.is_issued else "Available"
        return f"[{self.book_id}] '{self.title}' by {self.author} - {status}"


class Library:
    def __init__(self, filename="library.json"):
        self.filename = filename
        self.books = {}  # dict of book_id -> Book, for O(1) lookup
        self.load_inventory()

    # ---------- Persistence ----------
    def load_inventory(self):
        if os.path.exists(self.filename):
            with open(self.filename, "r") as file:
                raw = json.load(file)
                self.books = {bid: Book.from_dict(b) for bid, b in raw.items()}

    def save_inventory(self):
        with open(self.filename, "w") as file:
            json.dump({bid: b.to_dict() for bid, b in self.books.items()}, file, indent=4)

    # ---------- Core operations ----------
    def add_book(self, book_id, title, author):
        if book_id in self.books:
            print(f"Error: Book ID '{book_id}' already exists.")
            return
        self.books[book_id] = Book(book_id, title, author)
        self.save_inventory()
        print(f"Book '{title}' added.")

    def issue_book(self, book_id):
        book = self.books.get(book_id)
        if book is None:
            print("Error: Book not found.")
        elif book.is_issued:
            print(f"'{book.title}' is already issued.")
        else:
            book.is_issued = True
            self.save_inventory()
            print(f"Book '{book.title}' issued successfully.")

    def return_book(self, book_id):
        book = self.books.get(book_id)
        if book is None:
            print("Error: Book not found.")
        elif not book.is_issued:
            print(f"'{book.title}' was not issued.")
        else:
            book.is_issued = False
            self.save_inventory()
            print(f"Book '{book.title}' returned successfully.")

    def search(self, query):
        query = query.lower()
        results = [
            b for b in self.books.values()
            if query in b.title.lower() or query in b.author.lower()
        ]
        if results:
            print(f"Found {len(results)} match(es):")
            for b in results:
                print(f"  {b}")
        else:
            print("No matching books found.")
        return results

    def generate_report(self):
        total_books = len(self.books)
        issued_books = sum(1 for b in self.books.values() if b.is_issued)
        print(f"Total Books: {total_books} | Issued: {issued_books} | Available: {total_books - issued_books}")


# ---------- Simple CLI demo ----------
if __name__ == "__main__":
    lib = Library()

    lib.add_book("B001", "Python Crash Course", "Eric Matthes")
    lib.add_book("B002", "Clean Code", "Robert C. Martin")
    lib.add_book("B003", "The Pragmatic Programmer", "Andrew Hunt")

    lib.issue_book("B001")
    lib.issue_book("B001")  # already issued, should warn

    lib.search("python")
    lib.search("Martin")

    lib.return_book("B001")

    lib.generate_report()