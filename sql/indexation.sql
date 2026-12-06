USE LibraryDB;
SET STATISTICS IO ON;
SET STATISTICS TIME ON;

SELECT ReaderID, FirstName, LastName, Email, City
FROM Readers
WHERE LastName = 'LastName100';

SELECT BookID, Title, Genre, Price
FROM Books
WHERE Genre = 'Story' AND Price > 500;

SELECT b.Title, b.Genre, a.FirstName, a.LastName
FROM Books b
INNER JOIN Authors a ON b.AuthorID = a.AuthorID
WHERE a.LastName = 'Shakespeare';

SELECT l.LoanID, b.Title, r.FirstName, r.LastName, l.LoanDate
FROM Loans l
INNER JOIN Books b ON l.BookID = b.BookID
INNER JOIN Readers r ON l.ReaderID = r.ReaderID
WHERE l.Status = 'Active'
ORDER BY l.LoanDate DESC;

CREATE NONCLUSTERED INDEX IX_Readers_LastName
ON Readers(LastName);

CREATE NONCLUSTERED INDEX IX_Books_Genre_Price
ON Books(Genre, Price);

SELECT BookID, Title, Genre, Price
FROM Books
WHERE Price > 500;

DROP INDEX IX_Readers_LastName ON Readers;
DROP INDEX IX_Books_AuthorID ON Books;

CREATE NONCLUSTERED INDEX IX_Readers_LastName_Covering
ON Readers(LastName)
INCLUDE (FirstName, Email, City);

CREATE NONCLUSTERED INDEX IX_Books_AuthorID
ON Books(AuthorID);

SELECT b.Title, b.Genre, a.FirstName, a.LastName
FROM Books b
INNER JOIN Authors a ON b.AuthorID = a.AuthorID
WHERE a.LastName = 'Shakespeare';

SELECT b.AuthorID, a.FirstName, a.LastName
FROM Authors a
INNER JOIN Books b ON a.AuthorID = b.AuthorID
WHERE a.LastName = 'Shakespeare';


CREATE NONCLUSTERED INDEX IX_Loans_Active
ON Loans(LoanDate, Status)
WHERE Status = 'Active';

DROP INDEX IX_Loans_Active ON Loans

SELECT LoanID, BookID, ReaderID, LoanDate
FROM Loans
WHERE Status = 'Active'
ORDER BY LoanDate DESC;

SELECT LoanID, BookID, ReaderID, LoanDate
FROM Loans
WHERE Status = 'Returned'
ORDER BY LoanDate DESC;

SELECT LoanDate
FROM Loans
WHERE Status = 'Active'
ORDER BY LoanDate DESC;

SELECT LoanDate
FROM Loans
WHERE Status = 'Returned'
ORDER BY LoanDate DESC;

CREATE NONCLUSTERED INDEX IX_Readers_LastName
ON Readers(LastName)
INCLUDE(ReaderID, FirstName, Email, City) 

SELECT l.LoanID, b.Title, r.FirstName, r.LastName, l.LoanDate
FROM Loans l
INNER JOIN Books b ON l.BookID = b.BookID
INNER JOIN Readers r ON l.ReaderID = r.ReaderID
WHERE l.Status = 'Active'
ORDER BY l.LoanDate DESC;

