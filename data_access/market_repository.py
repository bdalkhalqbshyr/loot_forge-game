"""Persist exchange offers, demand and partial fills."""

from core.market.market_listing import MarketListing
from core.market.market_transaction import MarketTransaction


def load(connection, item_by_id):
    listings = tuple(MarketListing(
        row["ListingID"], row["SellerID"], item_by_id(row["ItemID"]), row["Quantity"],
        row["Price"], row["StatusID"]
    ) for row in connection.execute("SELECT * FROM MarketListing ORDER BY ListingID"))
    demand = tuple(tuple(row) for row in connection.execute(
        "SELECT ItemID, RecentDemand FROM MarketDemand ORDER BY ItemID"
    ))
    fills = tuple(MarketTransaction(*row) for row in connection.execute("""
        SELECT ListingID, SellerCharacterID, BuyerCharacterID, Quantity, UnitPrice
        FROM MarketTransaction ORDER BY TransactionID
    """))
    return listings, demand, fills


def save(connection, snapshot):
    listings, demand, fills = snapshot
    connection.execute("DELETE FROM MarketTransaction")
    listing_ids = {row.listing_id for row in listings}
    old_ids = tuple(row[0] for row in connection.execute("SELECT ListingID FROM MarketListing"))
    connection.executemany("DELETE FROM MarketListing WHERE ListingID = ?",
                           ((identity,) for identity in old_ids if identity not in listing_ids))
    connection.execute("DELETE FROM MarketDemand")
    connection.executemany("""
        INSERT INTO MarketListing (ListingID, ItemID, SellerID, Quantity, Price, StatusID)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(ListingID) DO UPDATE SET Quantity = excluded.Quantity, Price = excluded.Price,
            StatusID = excluded.StatusID
    """, ((row.listing_id, row.item.item_id, row.seller_character_id, row.quantity, row.price_per_unit, row.status_id)
          for row in listings))
    connection.executemany("""
        INSERT INTO MarketDemand (ItemID, RecentDemand) VALUES (?, ?)
        ON CONFLICT(ItemID) DO UPDATE SET RecentDemand = excluded.RecentDemand
    """, demand)
    connection.executemany("""
        INSERT INTO MarketTransaction
        (ListingID, SellerCharacterID, BuyerCharacterID, Quantity, UnitPrice, TotalPrice)
        VALUES (?, ?, ?, ?, ?, ?)
    """, ((row.listing_id, row.seller_character_id, row.buyer_character_id, row.quantity,
           row.unit_price, row.total_price) for row in fills))
