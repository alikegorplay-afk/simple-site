// static/js/cart.js

class CartManager {
    constructor() {
        this.cartKey = 'user_cart';
        this.init();
    }

    init() {
        // Загружаем корзину при загрузке страницы
        this.loadCart();
        this.updateCartDisplay();
        this.setupEventListeners();
    }

    // Загрузка корзины из cookies
    loadCart() {
        const cartData = getCookie(this.cartKey);
        this.cart = cartData ? JSON.parse(cartData) : {};
    }

    // Сохранение корзины в cookies
    saveCart() {
        setCookie(this.cartKey, JSON.stringify(this.cart), 30);
        this.updateCartDisplay();
    }

    // Добавление товара в корзину
    addToCart(productId, quantity = 1) {
        if (this.cart[productId]) {
            this.cart[productId] += quantity;
        } else {
            this.cart[productId] = quantity;
        }
        this.saveCart();
        this.showNotification(`Товар добавлен в корзину!`);
    }

    // Удаление товара из корзины
    removeFromCart(productId) {
        if (this.cart[productId]) {
            delete this.cart[productId];
            this.saveCart();
        }
    }

    // Изменение количества
    updateQuantity(productId, quantity) {
        if (quantity <= 0) {
            this.removeFromCart(productId);
        } else {
            this.cart[productId] = quantity;
            this.saveCart();
        }
    }

    // Получение общего количества товаров
    getTotalItems() {
        return Object.values(this.cart).reduce((total, qty) => total + qty, 0);
    }

    // Получение общей суммы (если есть цены)
    getTotalPrice(products) {
        return Object.entries(this.cart).reduce((total, [productId, quantity]) => {
            const product = products.find(p => p.id == productId);
            return total + (product ? product.price * quantity : 0);
        }, 0);
    }

    updateCartDisplay() {
        const cartCount = document.getElementById('cart-count');
        if (cartCount) {
            cartCount.textContent = this.getTotalItems();
        }
    }

    // Настройка обработчиков событий
    setupEventListeners() {
        // Обработчики для кнопок "Добавить в корзину"
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('add-to-cart-btn')) {
                console.log('hell owlrd');
                
                const productId = e.target.dataset.productId;
                const quantity = parseInt(document.getElementById("quantity").value) || 1;
                this.addToCart(productId, quantity);
            }
        });

        // Обработчик для кнопки очистки корзины
        const clearCartBtn = document.getElementById('clear-cart');
        if (clearCartBtn) {
            clearCartBtn.addEventListener('click', () => {
                this.clearCart();
            });
        }
    }

    // Очистка корзины
    clearCart() {
        this.cart = {};
        this.saveCart();
        this.showNotification('Корзина очищена!');
    }

    // Получение содержимого корзины
    getCart() {
        return this.cart;
    }
}