class Product:
    def __init__(self, name: str, price: float, quantity_sold: int):
        self.name = name
        self.price = price
        self.quantity_sold = quantity_sold

    def calculate_revenue(self) -> float:
        return self.price * self.quantity_sold