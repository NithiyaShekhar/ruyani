from pydantic import BaseModel, ConfigDict
from typing import List
from pydantic import BaseModel, ConfigDict, Field
from typing import List, Literal
class ProductResponse(BaseModel):
    id: int
    name: str
    img: str
    desc: str
    price: float
    size: str
    category: str
    badge: str | None = None
    inStock: bool
    stock_quantity: int
    features: list[str]
    howToUse: list[str]

    model_config = ConfigDict(from_attributes=True)

class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int

class OrderComboCreate(BaseModel):
    combo_code: Literal[
        "natural-freshness-trio",
        "herbal-soap-lovers",
        "complete-soap-collection",
        "daily-freshness",
        "herbal-hair-care",
        "premium-glow",
        "soap-lovers",
    ]
    quantity: int = Field(gt=0)
    selected_products: List[str] = Field(default_factory=list)

class OrderCreate(BaseModel):
    customer_name: str
    customer_phone: str
    customer_address: str
    items: List[OrderItemCreate] = Field(default_factory=list)
    combos: List[OrderComboCreate] = Field(default_factory=list)

