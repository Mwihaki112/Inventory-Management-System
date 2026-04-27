# Inventory Management System (Flask + CLI)


## Table of Contents
- [Project Description](#project-description)
- [Features](#features)
- [Technologies Used](#technologies-used)
- [Setup Instructions](#setup-instructions)
- [How to Use](#how-to-use)
- [API Endpoints](#api-endpoints)
- [Folder Structure](#folder-structure)
- [Future Improvements](#future-improvements)
- [Author](#author)


## Project Description
Inventory Management System is a Python-based application that allows retail employees to manage product inventory through a Flask REST API and a CLI interface.

The application demonstrates core backend development concepts including RESTful APIs, CRUD operations, external API integration, and unit testing. The Flask backend handles all data operations while the CLI provides an interactive interface for employees to manage stock.


## Features
- Add new inventory items
- View all inventory items
- Retrieve a single item by ID
- Update item price, stock, or name
- Delete an item
- Fetch real-time product details from the OpenFoodFacts API using a barcode
- Auto-enrich inventory items with product data when a barcode is provided
- Unit tested endpoints with mocked external API calls


## Technologies Used
### Backend
- Python 3
- Flask
- Flask RESTful API principles

### External API
- [OpenFoodFacts API](https://world.openfoodfacts.org/)

### CLI
- Python (requests library)

### Testing
- pytest
- unittest.mock


## Setup Instructions

1. Clone the repository
git clone https://github.com/Mwihaki112/Inventory-api.git


2. Navigate into the project folder
cd Inventory-api


3. Install dependencies
pip install flask requests pytest


4. Start the Flask serve
python app.py

The Flask server will run on: http://127.0.0.1:5000


5. Start the CLI (in a second terminal)
python cli.py



## How to Use
- Run python app.py to start the server
- Run python cli.py in a separate terminal to open the menu
- Select option 1 to view all inventory
- Select option 2 to add a new item (optionally provide a barcode to auto-fill product details)
- Select option 3 to update an item's price, stock, or name
- Select option 4 to delete an item
- Select option 5 to fetch a product directly from OpenFoodFacts using a barcode


## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /inventory | Retrieve all inventory items |
| GET | /inventory/<id> | Retrieve a single item by ID |
| POST | /inventory | Add a new item |
| PATCH | /inventory/<id> | Update an item's price, stock, or name |
| DELETE | /inventory/<id> | Delete an item |
| GET | /product/<barcode> | Fetch product details from OpenFoodFacts |


## Folder Structure

Inventory-api/
├── app.py          # Flask REST API
├── cli.py          # CLI interface
├── test_app.py     # pytest test suite
└── README.md


## Future Improvements
- Add form validation and more detailed error messages
- Connect to a real database (SQLite / PostgreSQL)
- Add authentication for admin access
- Build a React frontend for a full-stack version
- Deploy the API (Render / Railway)
- Add pagination for large inventories


## Author
Agnes Ng'ang'a
GitHub: https://github.com/Mwihaki112