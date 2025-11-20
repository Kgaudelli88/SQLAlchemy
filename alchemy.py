from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship

# Create an engine and base
engine = create_engine('sqlite:///shop.db')
Base = declarative_base()
Session = sessionmaker(bind=engine)
session = Session()

# Create a User table
class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    
    def __repr__(self):
        return f'<User {self.name}>'

# Create a Product table
class Product(Base):
    __tablename__ = 'products'
    
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    price = Column(Integer, nullable=False)
    
    def __repr__(self):
        return f'<Product {self.name}>'

# Create an Order table
class Order(Base):
    __tablename__ = 'orders'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    quantity = Column(Integer, nullable=False)
    status = Column(Boolean, nullable=False, default=False)  # False = not shipped, True = shipped
    
    # Relationships
    user = relationship('User', backref='orders')
    product = relationship('Product', backref='orders')
    
    def __repr__(self):
        return f'<Order {self.id}: User {self.user_id}, Product {self.product_id}, Shipped {self.status}>'

# Create the tables in the SQLite database
Base.metadata.create_all(engine)

# Add 3 users
user1 = User(name='Kelvin', email='kelvin@example.com')
user2 = User(name='Shere', email='shere@example.com')
user3 = User(name='Christian', email='christian@example.com')

session.add_all([user1, user2, user3])
session.commit()

print("Added 3 users: Kelvin, Shere, Christian")

# Add 5 products
product1 = Product(name='shoes', price=50)
product2 = Product(name='shirts', price=30)
product3 = Product(name='pants', price=40)
product4 = Product(name='jackets', price=80)
product5 = Product(name='hats', price=20)

session.add_all([product1, product2, product3, product4, product5])
session.commit()

print("Added 5 products: shoes, shirts, pants, jackets, hats")

# Add 4 orders with different quantities and shipped status
order1 = Order(user_id=1, product_id=1, quantity=2, status=False)  # Kelvin orders 2 shoes (not shipped)
order2 = Order(user_id=2, product_id=2, quantity=5, status=True)   # Shere orders 5 shirts (shipped)
order3 = Order(user_id=3, product_id=4, quantity=1, status=False)  # Christian orders 1 jacket (not shipped)
order4 = Order(user_id=1, product_id=5, quantity=3, status=True)   # Kelvin orders 3 hats (shipped)

session.add_all([order1, order2, order3, order4])
session.commit()

print("Added 4 orders with different quantities")

print("\n" + "="*50)
print("QUERYING DATABASE")
print("="*50)

# 1. Retrieve all users and print their information
print("\n1. All Users:")
users = session.query(User).all()
for user in users:
    print(f"ID: {user.id}, Name: {user.name}, Email: {user.email}")

# 2. Retrieve all products and print their name and price
print("\n2. All Products:")
products = session.query(Product).all()
for product in products:
    print(f"Name: {product.name}, Price: ${product.price}")

# 3. Retrieve all orders, showing the user's name, product name, and quantity
print("\n3. All Orders (with shipped status):")
orders = session.query(Order).all()
for order in orders:
    shipped = 'Yes' if order.status else 'No'
    print(f"User: {order.user.name}, Product: {order.product.name}, Quantity: {order.quantity}, Shipped: {shipped}")

# 3b. Query all orders that are not shipped
print("\n3b. Orders NOT shipped:")
not_shipped_orders = session.query(Order).filter_by(status=False).all()
for order in not_shipped_orders:
    print(f"Order {order.id}: User {order.user.name}, Product {order.product.name}, Qty {order.quantity}")

# 3c. Count total number of orders per user
print("\n3c. Order counts per user:")
from sqlalchemy import func
order_counts = session.query(User.name, func.count(Order.id)).join(Order, User.id == Order.user_id).group_by(User.id).all()
for name, count in order_counts:
    print(f"User: {name}, Orders: {count}")

# 4. Update a product's price
print("\n4. Updating product price:")
product_to_update = session.query(Product).filter_by(name='shoes').first()
print(f"Old price for {product_to_update.name}: ${product_to_update.price}")
product_to_update.price = 65
session.commit()
print(f"New price for {product_to_update.name}: ${product_to_update.price}")

# 5. Delete a user by ID
print("\n5. Deleting user by ID:")
user_to_delete = session.query(User).filter_by(id=2).first()
if user_to_delete:
    print(f"Deleting user: {user_to_delete.name}")
    session.delete(user_to_delete)
    session.commit()
    print("User deleted successfully")
    
    # Show remaining users
    print("\nRemaining users:")
    remaining_users = session.query(User).all()
    for user in remaining_users:
        print(f"ID: {user.id}, Name: {user.name}, Email: {user.email}")
