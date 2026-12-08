from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from database import SessionLocal
from models import Product, Order, OrderItem
from schemas import ProductResponse, OrderCreate, OrderItemCreate

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://localhost:3000",
    "https://www.ruyaninaturals.com",
    "https://ruyaninaturals.com",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Database dependency
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


@app.get("/")
def home():
    return {"message": "Welcome to Ruyani Naturals API"}


@app.get("/products", response_model=list[ProductResponse])
def get_products(db: Session = Depends(get_db)):
    products = db.query(Product).all()
    return products


@app.get("/products/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(Product, product_id)

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return product

@app.patch("/products/{product_id}/stock")
def update_stock(
    product_id: int,
    quantity: int,
    db: Session = Depends(get_db)
):
    product = db.get(Product, product_id)

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    if quantity < 0:
        raise HTTPException(
            status_code=400,
            detail="Stock quantity cannot be negative"
        )

    product.stock_quantity = quantity
    product.inStock = quantity > 0

    db.commit()
    db.refresh(product)

    return {
        "message": "Stock updated successfully",
        "product_id": product.id,
        "stock_quantity": product.stock_quantity,
        "inStock": product.inStock
    }


SOAP_OPTIONS = [
    "Rose Petals Soap",
    "Red Wine Soap",
    "Charcoal Soap",
    "Kuppaimeni Soap",
    "Kumkumadi Soap",
    "Manjista Soap",
]

FACEWASH_OPTIONS = [
    "Coffee Glow Facewash",
    "Kumkumadi Facewash",
]

COMBO_DEFINITIONS = {
    "natural-freshness-trio": {
        "name": "Natural Freshness Trio",
        "products": [
            "Rose Petals Soap",
            "Red Wine Soap",
            "Charcoal Soap",
        ],
        "offer_price": 299,
        "type": "fixed",
    },
    "herbal-soap-lovers": {
        "name": "Herbal Soap Lovers Combo",
        "products": [
            "Kuppaimeni Soap",
            "Kumkumadi Soap",
            "Manjista Soap",
            "Rose Petals Soap",
        ],
        "offer_price": 409,
        "type": "fixed",
    },
    "complete-soap-collection": {
        "name": "Complete Ruyani Soap Collection",
        "products": SOAP_OPTIONS,
        "offer_price": 599,
        "type": "fixed",
    },
    "daily-freshness": {
        "name": "Daily Freshness",
        "offer_price": 549,
        "type": "daily",
    },
    "herbal-hair-care": {
        "name": "Herbal Hair Care",
        "products": [
            "Shikakai Shampoo",
            "Herbal Hair Pack",
            "Hair Oil",
        ],
        "offer_price": 649,
        "type": "fixed",
    },
    "premium-glow": {
        "name": "Premium Glow",
        "offer_price": 899,
        "type": "premium",
    },
    "soap-lovers": {
        "name": "Soap Lovers",
        "offer_price": 449,
        "type": "custom-soaps",
    },
}


def get_combo_products(combo):
    definition = COMBO_DEFINITIONS.get(combo.combo_code)

    if not definition:
        raise HTTPException(
            status_code=400,
            detail="Invalid combo selected."
        )

    combo_type = definition["type"]
    selected = combo.selected_products

    if combo_type == "fixed":
        return definition["products"]

    if combo_type == "daily":
        if len(selected) != 3:
            raise HTTPException(
                status_code=400,
                detail="Daily Freshness requires 2 soaps and 1 face wash."
            )

        soaps = selected[:2]
        facewash = selected[2]

        if len(set(soaps)) != 2:
            raise HTTPException(
                status_code=400,
                detail="Please choose two different soaps."
            )

        if any(soap not in SOAP_OPTIONS for soap in soaps):
            raise HTTPException(
                status_code=400,
                detail="Invalid soap selection."
            )

        if facewash not in FACEWASH_OPTIONS:
            raise HTTPException(
                status_code=400,
                detail="Invalid face wash selection."
            )

        return selected

    if combo_type == "custom-soaps":
        if len(selected) != 3 or len(set(selected)) != 3:
            raise HTTPException(
                status_code=400,
                detail="Please select three different soaps."
            )

        if any(soap not in SOAP_OPTIONS for soap in selected):
            raise HTTPException(
                status_code=400,
                detail="Invalid soap selection."
            )

        return selected

    if combo_type == "premium":
        if len(selected) != 3:
            raise HTTPException(
                status_code=400,
                detail="Premium Glow requires serum, cream and one lip balm."
            )

        if selected[0] != "Kumkumadi Serum":
            raise HTTPException(
                status_code=400,
                detail="Invalid serum selection."
            )

        if selected[1] != "Kumkumadi Glow Cream":
            raise HTTPException(
                status_code=400,
                detail="Invalid cream selection."
            )

        if selected[2] not in [
            "Beetroot Lip Balm",
            "Berry Red Lip Balm",
        ]:
            raise HTTPException(
                status_code=400,
                detail="Please select a valid lip balm."
            )

        return selected

    raise HTTPException(
        status_code=400,
        detail="Invalid combo configuration."
    )


@app.post("/orders")
def create_order(order_data: OrderCreate, db: Session = Depends(get_db)):
    try:
        if not order_data.items and not order_data.combos:
            raise HTTPException(
                status_code=400,
                detail="Your order is empty."
            )

        # Lock product rows while checking and updating stock.
        all_products = db.query(Product).with_for_update().all()

        products_by_id = {product.id: product for product in all_products}
        products_by_name = {
            product.name.strip().lower(): product
            for product in all_products
        }

        
        # Aggregate quantities across regular products and combos.
        product_quantities = {}
        combo_names = []

        regular_product_total = 0
        combo_regular_total = 0
        combo_offer_total = 0
        combo_discount = 0

        # 1. Process regular products
        for item in order_data.items:
            if item.quantity <= 0:
                raise HTTPException(
                    status_code=400,
                    detail="Product quantity must be greater than zero."
                )

            product = products_by_id.get(item.product_id)

            if not product:
                raise HTTPException(
                    status_code=404,
                    detail=f"Product ID {item.product_id} not found."
                )

            product_quantities[product.id] = (
                product_quantities.get(product.id, 0) + item.quantity
            )

            regular_product_total += float(product.price) * item.quantity

        # 2. Process combos
        for combo in order_data.combos:
            definition = COMBO_DEFINITIONS.get(combo.combo_code)

            if not definition:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid combo selected."
                )

            selected_products = get_combo_products(combo)

            current_combo_regular_total = 0

            for product_name in selected_products:
                product = products_by_name.get(
                    product_name.strip().lower()
                )

                if not product:
                    raise HTTPException(
                        status_code=404,
                        detail=f"Combo product not found: {product_name}"
                    )

                # Add combo products to inventory calculation
                product_quantities[product.id] = (
                    product_quantities.get(product.id, 0)
                    + combo.quantity
                )

                current_combo_regular_total += float(product.price)

            # Use the advertised combo price
            offer_price = float(definition["offer_price"])

            combo_regular_total += (
                current_combo_regular_total * combo.quantity
            )

            combo_offer_total += offer_price * combo.quantity

            # Calculate discount only when offer price is lower
            combo_discount += (
                max(current_combo_regular_total - offer_price, 0)
                * combo.quantity
            )

            selected_summary = ", ".join(selected_products)

            combo_names.append(
                f"{definition['name']} "
                f"({selected_summary}) x {combo.quantity}"
            )

        # 3. Validate stock for all products
        for product_id, quantity in product_quantities.items():
            product = products_by_id[product_id]

            if product.stock_quantity < quantity:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Only {product.stock_quantity} units of "
                        f"{product.name} are available."
                    )
                )

        # 4. Calculate final order amount
        # For combos priced above their individual product total,
        # use the advertised combo price as the subtotal.
        combo_subtotal = sum(
            max(
                sum(
                    float(products_by_name[name.strip().lower()].price)
                    for name in get_combo_products(combo)
                ),
                float(COMBO_DEFINITIONS[combo.combo_code]["offer_price"])
            ) * combo.quantity
            for combo in order_data.combos
        )

        subtotal = round(
            regular_product_total + combo_subtotal, 2
        )

        discount_amount = round(combo_discount, 2)

        total_amount = round(
            regular_product_total + combo_offer_total, 2
        )


        # Create order.
        new_order = Order(
            customer_name=order_data.customer_name,
            customer_phone=order_data.customer_phone,
            customer_address=order_data.customer_address,
            total_amount=total_amount,
            discount_amount=discount_amount,
            combo_summary=", ".join(combo_names) if combo_names else None,
        )

        db.add(new_order)
        db.flush()

        # Save order items and update stock.
        for product_id, quantity in product_quantities.items():
            product = products_by_id[product_id]

            db.add(
                OrderItem(
                    order_id=new_order.id,
                    product_id=product.id,
                    product_name=product.name,
                    quantity=quantity,
                    price=product.price,
                )
            )

            product.stock_quantity -= quantity
            product.inStock = product.stock_quantity > 0

        db.commit()

        return {
            "message": "Order placed successfully",
            "order_id": new_order.id,
            "subtotal_amount": subtotal,
            "discount_amount": discount_amount,
            "total_amount": total_amount,
            "combo_summary": new_order.combo_summary,
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as error:
        db.rollback()
        print("Order creation error:", error)
        raise HTTPException(
            status_code=500,
            detail="Unable to place order. Please try again."
        )
