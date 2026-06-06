import matplotlib.pyplot as plt
# Bond Pricing Engine

def bond_price(face_value, coupon_rate, market_rate, years_to_maturity):
    """
    Calculates the price of a fixed-coupon bond.

    PARAMETERS:
    face_value = bond's par value (e.g. $1,000)
    coupon_rate = annual coupon rate as a decimal (e.g. 0.05 for 5%)
    market_rate = current market yield as a decimal
    years_to_maturity = number of years until maturity

    RETURNS:
    Present value of all future bond cash flows
    """

    # Calculate the annual coupon payment
    coupon_payment = face_value * coupon_rate

    # Initialize the present value of coupons
    pv_coupons = 0

    # Discount each coupon payment back to today
    for t in range(1, years_to_maturity + 1):
        pv_coupons += coupon_payment / ((1 + market_rate) ** t)

    # Discount the face value repayment back to today
    pv_face = face_value / ((1 + market_rate) ** years_to_maturity)

    # Bond price equals PV of coupons plus PV of face value
    return pv_coupons + pv_face

def yield_sensitivity_table(face_value, coupon_rate, years_to_maturity):
    """
    Shows how the bond price changes at different market yields.
    """

    print("\n=== Yield Sensitivity Table ===")
    print("Yield      Bond Price")
    print("----------------------")

    # Test bond prices for yields from 1% to 10%
    for yield_percent in range(1, 11):

        # Convert percentage to decimal
        market_rate = yield_percent / 100

        # Calculate bond price at this yield
        price = bond_price(
            face_value,
            coupon_rate,
            market_rate,
            years_to_maturity
        )

        # Print yield and price
        print(f"{yield_percent}%         ${price:.2f}")

def plot_bond_prices(face_value, coupon_rate, years_to_maturity):

    yields = []
    prices = []

    for yield_percent in range(1, 101):

        market_rate = yield_percent / 1000

        price = bond_price(
            face_value,
            coupon_rate,
            market_rate,
            years_to_maturity
        )

        yields.append(market_rate * 100)
        prices.append(price)

    plt.plot(yields, prices, linewidth=2)

    # Horizontal line at par value
    plt.axhline(
        y=face_value,
        linestyle="--",
        color = "red",
        label = "Par Value"
    )

    # Vertical line at coupon rate
    plt.axvline(
        x=coupon_rate * 100,
        linestyle="--",
        color = "green",
        label = "Coupon Rate"
    )


    plt.legend()
    plt.title("Bond Price vs Yield")
    plt.xlabel("Yield (%)")
    plt.ylabel("Bond Price ($)")
    plt.grid(True)

    plt.show()
def macaulay_duration(
        face_value,
        coupon_rate,
        market_rate,
        years_to_maturity):
    """
    Calculates the Macaulay Duration of a bond.

    Macaulay Duration is the weighted average time
    it takes to receive the bond's cash flows.

    Returns duration in years.
    """

    # Calculate annual coupon payment
    coupon_payment = face_value * coupon_rate

    # Calculate the bond's current price
    # We need this later for the duration formula
    bond_price_value = bond_price(
        face_value,
        coupon_rate,
        market_rate,
        years_to_maturity
    )

    # This will store:
    # Σ[t × Present Value of Cash Flow]
    weighted_time_sum = 0

    # Loop through every coupon payment
    for t in range(1, years_to_maturity + 1):

        # Present value of coupon received at time t
        pv_coupon = (
            coupon_payment /
            ((1 + market_rate) ** t)
        )

        # Add t × PV(Coupon) to numerator
        weighted_time_sum += t * pv_coupon

    # Present value of face value repayment
    pv_face = (
        face_value /
        ((1 + market_rate) ** years_to_maturity)
    )

    # Add final principal repayment to numerator
    weighted_time_sum += (
        years_to_maturity * pv_face
    )

    # Macaulay Duration Formula:
    #
    # Duration =
    # Σ[t × PV(Cash Flow)]
    # --------------------
    # Bond Price
    #
    duration = (
        weighted_time_sum /
        bond_price_value
    )

    return duration

def modified_duration(
        face_value,
        coupon_rate,
        market_rate,
        years_to_maturity):
    """
    Calculates Modified Duration.

    Modified Duration estimates how much
    the bond price will change when
    interest rates change.
    """

    # First calculate Macaulay Duration
    macaulay = macaulay_duration(
        face_value,
        coupon_rate,
        market_rate,
        years_to_maturity
    )

    # Modified Duration Formula:
    #
    # D_mod = D_mac / (1 + yield)
    #
    mod_duration = (
        macaulay /
        (1 + market_rate)
    )

    return mod_duration

def interest_rate_shock_analysis(
        face_value,
        coupon_rate,
        market_rate,
        years_to_maturity):
    """
    Compares estimated bond price changes using Modified Duration
    against actual bond prices after interest rate shocks.
    """

    print("\n=== Interest Rate Shock Analysis ===")

    # Current bond price using today's market yield
    current_price = bond_price(
        face_value,
        coupon_rate,
        market_rate,
        years_to_maturity
    )

    # Modified Duration estimates price sensitivity to rate changes
    mod_duration = modified_duration(
        face_value,
        coupon_rate,
        market_rate,
        years_to_maturity
    )

    print(f"Current Price: ${current_price:.2f}")
    print(f"Modified Duration: {mod_duration:.2f}")

    print("\nShock        Duration Estimate     Actual Price")
    print("-----------------------------------------------")

    # Interest rate shocks: -2%, -1%, 0%, +1%, +2%
    shocks = [-0.02, -0.01, 0, 0.01, 0.02]

    for shock in shocks:

        # New yield after the rate shock
        new_yield = market_rate + shock

        # Skip impossible negative yields for this simple project
        if new_yield <= 0:
            continue


        bond_convexity = convexity(
            face_value,
            coupon_rate,
            market_rate,
            years_to_maturity
        )

        estimated_price_change_percent = (
                -mod_duration * shock
                + 0.5 * bond_convexity * (shock ** 2)
        )

        # Estimated price after the rate shock
        estimated_price = current_price * (
            1 + estimated_price_change_percent
        )

        # Actual price by repricing the bond at the new yield
        actual_price = bond_price(
            face_value,
            coupon_rate,
            new_yield,
            years_to_maturity
        )

        # Label the shock nicely
        if shock > 0:
            shock_label = f"+{shock * 100:.0f}%"
        elif shock < 0:
            shock_label = f"{shock * 100:.0f}%"
        else:
            shock_label = "0%"

        print(
            f"{shock_label:<12}"
            f"${estimated_price:<20.2f}"
            f"${actual_price:.2f}"
        )
def convexity(
        face_value,
        coupon_rate,
        market_rate,
        years_to_maturity):

    coupon_payment = face_value * coupon_rate

    bond_price_value = bond_price(
        face_value,
        coupon_rate,
        market_rate,
        years_to_maturity
    )

    convexity_sum = 0

    for t in range(1, years_to_maturity + 1):

        pv_coupon = (
            coupon_payment /
            ((1 + market_rate) ** t)
        )

        convexity_sum += (
            t * (t + 1) * pv_coupon
        )

    pv_face = (
        face_value /
        ((1 + market_rate) ** years_to_maturity)
    )

    convexity_sum += (
        years_to_maturity
        * (years_to_maturity + 1)
        * pv_face
    )

    bond_convexity = convexity_sum / (
        bond_price_value *
        ((1 + market_rate) ** 2)
    )

    return bond_convexity

def main():

    # Display program title
    print("=== Bond Pricing Calculator ===")

    # Gather user inputs
    face_value = float(input("Enter face value ($): "))

    # Divide by 100 to convert percentages to decimals
    coupon_rate = float(input("Enter coupon rate (%): ")) / 100

    # Divide by 100 to convert percentages to decimals
    market_rate = float(input("Enter market yield (%): ")) / 100

    years_to_maturity = int(input("Enter years to maturity: "))

    # Calculate the bond price
    price = bond_price(
        face_value,
        coupon_rate,
        market_rate,
        years_to_maturity
    )

    # Display the calculated price rounded to 2 decimals
    print(f"\nBond Price: ${price:.2f}")

    # Determine whether the bond is trading
    # at a premium, discount, or par
    if price > face_value:
        print("This bond is trading at a PREMIUM.")

    elif price < face_value:
        print("This bond is trading at a DISCOUNT.")

    else:
        print("This bond is trading at PAR.")

    # Show how bond price changes as market yields change
    yield_sensitivity_table(
        face_value,
        coupon_rate,
        years_to_maturity
    )
    plot_bond_prices(
        face_value,
        coupon_rate,
        years_to_maturity
)
    # Calculate durations
    duration = macaulay_duration(
        face_value,
        coupon_rate,
        market_rate,
        years_to_maturity
    )

    mod_duration = modified_duration(
        face_value,
        coupon_rate,
        market_rate,
        years_to_maturity
    )



    bond_convexity = convexity(
        face_value,
        coupon_rate,
        market_rate,
        years_to_maturity
    )
    # Display results
    print(f"\nMacaulay Duration: {duration:.2f} years")
    print(f"Modified Duration: {mod_duration:.2f}")
    print(f"Convexity: {bond_convexity:.2f}")

    print(
        f"A 1% increase in rates is expected to "
        f"change the bond price by approximately "
        f"{-mod_duration:.2f}%."
    )

    interest_rate_shock_analysis(
        face_value,
        coupon_rate,
        market_rate,
        years_to_maturity
    )

# Run the program when the file is executed
if __name__ == "__main__":
    main()