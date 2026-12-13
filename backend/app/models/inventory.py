
import uuid
from datetime import date, datetime

from sqlalchemy import (
    and_,
    BigInteger,
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship, foreign

from app.db.base import Base


class Category(Base):
    __tablename__ = "categories"

    __table_args__ = (
        UniqueConstraint("shop_id", "name", name="uq_categories_shop_name"),
        UniqueConstraint("id", "shop_id", name="uq_categories_id_shop"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    shop_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("shops.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(60), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    products: Mapped[list["Product"]] = relationship(
    back_populates="category",
    primaryjoin=lambda: and_(
        Category.id == foreign(Product.category_id),
        Category.shop_id == Product.shop_id,
    ),
)


class Supplier(Base):
    __tablename__ = "suppliers"

    __table_args__ = (
        UniqueConstraint("id", "shop_id", name="uq_suppliers_id_shop"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    shop_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("shops.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    contact_person: Mapped[str | None] = mapped_column(String(120))
    phone: Mapped[str | None] = mapped_column(String(50))
    email: Mapped[str | None] = mapped_column(String(120))
    address: Mapped[str | None] = mapped_column(Text)
    notes: Mapped[str | None] = mapped_column(Text)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    products: Mapped[list["Product"]] = relationship(
    back_populates="supplier",
    primaryjoin=lambda: and_(
        Supplier.id == foreign(Product.supplier_id),
        Supplier.shop_id == Product.shop_id,
    ),
)
    purchases: Mapped[list["Purchase"]] = relationship(back_populates="supplier")


class Product(Base):
    __tablename__ = "products"

    __table_args__ = (
        UniqueConstraint("shop_id", "sku", name="uq_products_shop_sku"),
        UniqueConstraint("id", "shop_id", name="uq_products_id_shop"),
        ForeignKeyConstraint(
            ["category_id", "shop_id"],
            ["categories.id", "categories.shop_id"],
            ondelete="RESTRICT",
            name="fk_products_category_shop",
        ),
        ForeignKeyConstraint(
            ["supplier_id", "shop_id"],
            ["suppliers.id", "suppliers.shop_id"],
            ondelete="RESTRICT",
            name="fk_products_supplier_shop",
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    shop_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("shops.id", ondelete="CASCADE"), nullable=False, index=True
    )
    sku: Mapped[str] = mapped_column(String(80), nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    category_id: Mapped[int | None] = mapped_column(BigInteger)
    barcode: Mapped[str | None] = mapped_column(String(80))
    unit: Mapped[str] = mapped_column(String(40), default="pieces", nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    purchase_cost: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    selling_price: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    current_quantity: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    average_cost: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    minimum_stock: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    supplier_id: Mapped[int | None] = mapped_column(BigInteger)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    category: Mapped[Category | None] = relationship(
    back_populates="products",
    primaryjoin=lambda: and_(
        Category.id == foreign(Product.category_id),
        Category.shop_id == Product.shop_id,
    ),
)
    supplier: Mapped[Supplier | None] = relationship(
    back_populates="products",
    primaryjoin=lambda: and_(
        Supplier.id == foreign(Product.supplier_id),
        Supplier.shop_id == Product.shop_id,
    ),
)
    movements: Mapped[list["StockMovement"]] = relationship(back_populates="product")


class Purchase(Base):
    __tablename__ = "purchases"

    __table_args__ = (
        UniqueConstraint(
            "shop_id", "purchase_reference", name="uq_purchases_shop_reference"
        ),
        UniqueConstraint("id", "shop_id", name="uq_purchases_id_shop"),
        ForeignKeyConstraint(
            ["supplier_id", "shop_id"],
            ["suppliers.id", "suppliers.shop_id"],
            ondelete="RESTRICT",
            name="fk_purchases_supplier_shop",
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    shop_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("shops.id", ondelete="CASCADE"), nullable=False, index=True
    )
    purchase_reference: Mapped[str] = mapped_column(String(100), nullable=False)
    supplier_id: Mapped[int | None] = mapped_column(BigInteger)
    purchase_date: Mapped[date] = mapped_column(Date, nullable=False)
    total_cost: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    payment_status: Mapped[str] = mapped_column(
        String(20), default="unpaid", nullable=False
    )
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    supplier: Mapped[Supplier | None] = relationship(back_populates="purchases")

    items: Mapped[list["PurchaseItem"]] = relationship(
        back_populates="purchase",
        cascade="all, delete-orphan",
        primaryjoin=lambda: and_(
            Purchase.id == foreign(PurchaseItem.purchase_id),
            Purchase.shop_id == PurchaseItem.shop_id,
        ),
    )


class PurchaseItem(Base):
    __tablename__ = "purchase_items"

    __table_args__ = (
        ForeignKeyConstraint(
            ["purchase_id", "shop_id"],
            ["purchases.id", "purchases.shop_id"],
            ondelete="CASCADE",
            name="fk_purchase_items_purchase_shop",
        ),
        ForeignKeyConstraint(
            ["product_id", "shop_id"],
            ["products.id", "products.shop_id"],
            ondelete="RESTRICT",
            name="fk_purchase_items_product_shop",
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    shop_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("shops.id", ondelete="CASCADE"), nullable=False, index=True
    )
    purchase_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    product_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    quantity: Mapped[int] = mapped_column(BigInteger, nullable=False)
    unit_cost: Mapped[int] = mapped_column(BigInteger, nullable=False)
    line_total: Mapped[int] = mapped_column(BigInteger, nullable=False)

    purchase: Mapped[Purchase] = relationship(
    back_populates="items",
    primaryjoin=lambda: and_(
        Purchase.id == foreign(PurchaseItem.purchase_id),
        Purchase.shop_id == PurchaseItem.shop_id,
    ),
)
    product: Mapped[Product] = relationship(
        primaryjoin=lambda: and_(
            Product.id == foreign(PurchaseItem.product_id),
            Product.shop_id == PurchaseItem.shop_id,
        ),
    )


class Sale(Base):
    __tablename__ = "sales"

    __table_args__ = (
        UniqueConstraint("shop_id", "sale_reference", name="uq_sales_shop_reference"),
        UniqueConstraint("id", "shop_id", name="uq_sales_id_shop"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    shop_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("shops.id", ondelete="CASCADE"), nullable=False, index=True
    )
    sale_reference: Mapped[str] = mapped_column(String(100), nullable=False)
    sale_date: Mapped[date] = mapped_column(Date, nullable=False)
    customer_name: Mapped[str | None] = mapped_column(String(160))
    total_revenue: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    total_cost: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    gross_profit: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    items: Mapped[list["SaleItem"]] = relationship(
    back_populates="sale",
    cascade="all, delete-orphan",
        primaryjoin=lambda: and_(
            Sale.id == foreign(SaleItem.sale_id),
            Sale.shop_id == SaleItem.shop_id,
    ),
)


class SaleItem(Base):
    __tablename__ = "sale_items"

    __table_args__ = (
        ForeignKeyConstraint(
            ["sale_id", "shop_id"],
            ["sales.id", "sales.shop_id"],
            ondelete="CASCADE",
            name="fk_sale_items_sale_shop",
        ),
        ForeignKeyConstraint(
            ["product_id", "shop_id"],
            ["products.id", "products.shop_id"],
            ondelete="RESTRICT",
            name="fk_sale_items_product_shop",
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    shop_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("shops.id", ondelete="CASCADE"), nullable=False, index=True
    )
    sale_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    product_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    quantity: Mapped[int] = mapped_column(BigInteger, nullable=False)
    selling_price: Mapped[int] = mapped_column(BigInteger, nullable=False)
    unit_cost_at_sale: Mapped[int] = mapped_column(BigInteger, nullable=False)
    line_revenue: Mapped[int] = mapped_column(BigInteger, nullable=False)
    line_cost: Mapped[int] = mapped_column(BigInteger, nullable=False)
    line_profit: Mapped[int] = mapped_column(BigInteger, nullable=False)

    sale: Mapped[Sale] = relationship(
    back_populates="items",
        primaryjoin=lambda: and_(
            Sale.id == foreign(SaleItem.sale_id),
            Sale.shop_id == SaleItem.shop_id,
    ),
)
    product: Mapped[Product] = relationship(
        primaryjoin=lambda: and_(
            Product.id == foreign(SaleItem.product_id),
            Product.shop_id == SaleItem.shop_id,
        ),
    )


class StockMovement(Base):
    __tablename__ = "stock_movements"

    __table_args__ = (
        ForeignKeyConstraint(
            ["product_id", "shop_id"],
            ["products.id", "products.shop_id"],
            ondelete="RESTRICT",
            name="fk_stock_movements_product_shop",
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    shop_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("shops.id", ondelete="CASCADE"), nullable=False, index=True
    )
    product_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    movement_type: Mapped[str] = mapped_column(String(40), nullable=False)
    quantity_change: Mapped[int] = mapped_column(BigInteger, nullable=False)
    quantity_before: Mapped[int] = mapped_column(BigInteger, nullable=False)
    quantity_after: Mapped[int] = mapped_column(BigInteger, nullable=False)
    unit_cost: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    total_cost: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    reference_type: Mapped[str | None] = mapped_column(String(40))
    reference_id: Mapped[int | None] = mapped_column(BigInteger)
    reference: Mapped[str | None] = mapped_column(String(160))
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    product: Mapped[Product] = relationship(back_populates="movements")


class Setting(Base):
    __tablename__ = "settings"

    shop_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("shops.id", ondelete="CASCADE"), primary_key=True
    )
    key: Mapped[str] = mapped_column(String(50), primary_key=True)
    value: Mapped[str] = mapped_column(Text, nullable=False)
