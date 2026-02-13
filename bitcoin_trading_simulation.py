import pandas as pd
import numpy as np

def simulate_bitcoin_prices(days=60, start_price=30000, volatility=0.05, drift=0.001):
    """
    Simulates Bitcoin price data using a geometric Brownian motion model.
    """
    prices = [start_price]
    for _ in range(days - 1):
        # random_shock = np.random.normal(0, volatility)
        # price = prices[-1] * (1 + drift + random_shock)

        # More accurate GBM step:
        # P_t = P_{t-1} * exp((mu - 0.5 * sigma^2) + sigma * Z)
        # Assuming dt = 1 day
        shock = np.random.normal(0, 1)
        change = (drift - 0.5 * volatility**2) + volatility * shock
        price = prices[-1] * np.exp(change)
        prices.append(price)

    return prices

def run_simulation():
    # Set seed for reproducibility
    np.random.seed(1)

    # Simulate prices
    days = 60
    prices = simulate_bitcoin_prices(days=days)

    # Create DataFrame
    dates = pd.date_range(start="2023-01-01", periods=days)
    df = pd.DataFrame({'Date': dates, 'Price': prices})

    # Calculate Moving Averages
    df['MA7'] = df['Price'].rolling(window=7).mean()
    df['MA30'] = df['Price'].rolling(window=30).mean()

    # Initialize trading variables
    cash = 10000.0
    holdings = 0.0
    portfolio_value = cash

    # Ledger to store trades
    ledger = []

    # print("Simulated Bitcoin Price Data (First 5 rows):")
    # print(df.head())

    print("Starting Simulation...")
    print(f"Initial Portfolio: Cash=${cash:.2f}, Holdings={holdings} BTC")

    # Iterate through the data
    # We need at least 30 days of data for MA30 to be valid
    # So we start trading logic from day 30 onwards?
    # Or just check for valid values.

    position = None # 'LONG' or None (assuming we only buy/sell, not short)

    for i in range(1, len(df)):
        current_date = df.loc[i, 'Date']
        current_price = df.loc[i, 'Price']
        ma7 = df.loc[i, 'MA7']
        ma30 = df.loc[i, 'MA30']

        prev_ma7 = df.loc[i-1, 'MA7']
        prev_ma30 = df.loc[i-1, 'MA30']

        # Check if MAs are available
        if pd.isna(ma7) or pd.isna(ma30) or pd.isna(prev_ma7) or pd.isna(prev_ma30):
            continue

        # Golden Cross: MA7 crosses above MA30
        if prev_ma7 <= prev_ma30 and ma7 > ma30:
            if position != 'LONG':
                # Buy
                amount_to_buy = cash / current_price
                holdings = amount_to_buy
                cash = 0
                position = 'LONG'
                ledger.append({
                    'Date': current_date,
                    'Action': 'BUY',
                    'Price': current_price,
                    'Amount': amount_to_buy,
                    'Value': amount_to_buy * current_price
                })
                print(f"[{current_date.date()}] BUY at ${current_price:.2f}. Holdings: {holdings:.6f} BTC")

        # Death Cross: MA7 crosses below MA30
        elif prev_ma7 >= prev_ma30 and ma7 < ma30:
            if position == 'LONG':
                # Sell
                amount_to_sell = holdings
                cash = amount_to_sell * current_price
                holdings = 0
                position = None
                ledger.append({
                    'Date': current_date,
                    'Action': 'SELL',
                    'Price': current_price,
                    'Amount': amount_to_sell,
                    'Value': amount_to_sell * current_price
                })
                print(f"[{current_date.date()}] SELL at ${current_price:.2f}. Cash: ${cash:.2f}")

    # Final Portfolio Value
    final_price = df.iloc[-1]['Price']
    final_value = cash + (holdings * final_price)

    print("\n--- Trading Ledger ---")
    if not ledger:
        print("No trades made.")
    else:
        ledger_df = pd.DataFrame(ledger)
        print(ledger_df)

    print("\n--- Final Performance ---")
    print(f"Initial Value: $10000.00")
    print(f"Final Value:   ${final_value:.2f}")
    print(f"Return:        {((final_value - 10000) / 10000) * 100:.2f}%")

if __name__ == "__main__":
    run_simulation()
