

def _fmt(price: int | None) -> str:
    if price is None:
        return "—"
    millions = price / 1_000_000
    return f"{millions:,.0f}M" if millions >= 1 else f"{price:,}"


def build_undervalued_message(vehicle, avg) -> str:
    discount = round((1 - vehicle.price / avg.average_price) * 100)
    return (
        "🚗 <b>Opportunity Found</b>\n\n"
        f"Model: {vehicle.brand} {vehicle.model}\n"
        f"Year: {vehicle.year}\n\n"
        f"Price: {_fmt(vehicle.price)}\n"
        f"Market Average: {_fmt(avg.average_price)}\n"
        f"Discount: {discount}%\n\n"
        f"<a href='{vehicle.url}'>View listing</a>"
    )


def build_price_drop_message(vehicle, history) -> str:
    diff = (history.old_price or 0) - (history.new_price or 0)
    return (
        "📉 <b>Price Drop Detected</b>\n\n"
        f"Model: {vehicle.brand} {vehicle.model}\n"
        f"Year: {vehicle.year}\n\n"
        f"Previous Price: {_fmt(history.old_price)}\n"
        f"New Price: {_fmt(history.new_price)}\n"
        f"Difference: -{_fmt(diff)}\n\n"
        f"<a href='{vehicle.url}'>View listing</a>"
    )
