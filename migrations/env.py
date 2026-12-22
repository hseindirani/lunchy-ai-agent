from logging.config import fileConfig

from alembic import context
from database import Base, engine

from models.category import Category
from models.product import Product
from models.sale import Sale
from models.sale_item import SaleItem
from models.ingredient import Ingredient
from models.recipe import Recipe
from models.stock import Stock
from models.stock_movement import StockMovement
from models.document import Document
from models.document_chunk import DocumentChunk
from models.supplier import Supplier
from models.supplier_ingredient import SupplierIngredient
from models.purchase_order import PurchaseOrder
from models.purchase_order_item import PurchaseOrderItem
from models.purchase_order_approval import PurchaseOrderApproval
from models.conversation import Conversation
from models.message import Message
from models.user import User
from models.pending_action import PendingAction

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
# from myapp import mymodel
# target_metadata = mymodel.Base.metadata
target_metadata = Base.metadata

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = engine.url
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    with engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
