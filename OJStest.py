import requests
import JuiceShopBasket_sm1

class JuiceShopContext:
    def __init__(self):
        #данные для работы
        self.session = requests.Session()
        self.base_url = "http://localhost:3000"
        self.token = None
        self.basket_id = None
        
        self._fsm = JuiceShopBasket_sm1.JuiceShopTester_sm(self)
        
    def save_token(self, token):
        self.token = token
        self.session.headers.update({"Authorization": f"Bearer {token}"})
        print(f"[ACTION] Token saved: {token[:10]}...")

    def save_basket_id(self, basket_id):
        self.basket_id = basket_id
        print(f"[ACTION] Basket ID saved: {basket_id}")

    def log(self, message):
        print(f"[INFO] {message}")

    def log_error(self, message):
        print(f"[ERROR] {message}")

    def add_to_basket(self, product_id):
        url = f"{self.base_url}/api/BasketItems/"
        data = {"ProductId": product_id, "BasketId": self.basket_id, "quantity": 1}
        self.session.post(url, json=data)
        print(f"[API] POST /api/BasketItems/ -> Added product {product_id}")

    def set_valid(self, is_valid):
        print(f"[STATE] Coupon valid status set to: {is_valid}")

    def process_payment(self):
        print("[API] Processing payment... (Simulated)")


    def login(self, email, password):
        print(f"\n--- Attempting Login: {email} ---")
        url = f"{self.base_url}/rest/user/login"
        resp = self.session.post(url, json={"email": email, "password": password})
        
        if resp.status_code == 200:
            data = resp.json()
            # Сообщаем автомату: произошло событие Login с данными
            self._fsm.Login(data['authentication']['token'], data['authentication']['bid'])
        else:
            # Сообщаем автомату: произошло событие Login, но данные пустые (ошибка)
            self._fsm.Login(None, None)

    def add_item_signal(self):
        print("\n--- Triggering Add Item ---")
        self._fsm.AddItem(1) # ID продукта

    def apply_coupon(self, code):
        print(f"\n--- Applying Coupon: {code} ---")
                
        url = f"{self.base_url}/rest/basket/{self.basket_id}/coupon/{code}"
        resp = self.session.put(url)
        
        self._fsm.ApplyCoupon(code, resp.status_code)

if __name__ == "__main__":
    test = JuiceShopContext()
    
    # 1. Логин (Успешный переход)
    test.login("admin@juice-sh.op", "admin123")
    
    # 2. Добавление товара
    test.add_item_signal()
    
    # 3. Неверный купон (Должна сработать петля и log_error)
    test.apply_coupon("WRONG_CODE_123")
    
    # 4. Верный купон (Переход в CouponApplied)
    # (Нужен реальный код купона из Juice Shop, например "qjz5p3")
    test.apply_coupon("mNYT0hz3Wr")