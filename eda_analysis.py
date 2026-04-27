import pandas as pd
import matplotlib
# CRITICAL FIX 1: Force headless mode so Antigravity doesn't freeze waiting for a UI window
matplotlib.use('Agg') 
import matplotlib.pyplot as plt
import seaborn as sns
import os

# --- Configuration & File Paths ---
# Using raw strings or standardized paths for Mac
input_file = '/Volumes/sardesai /Data Projects /EDA - AI at super 7 /magnificent_7_macro_nexus_supercharged.csv'
output_dir = '/Volumes/sardesai /Data Projects /EDA - AI at super 7 /Antigravity Files'
output_excel = '/Volumes/sardesai /Data Projects /EDA - AI at super 7 /magnificent_7_macro_nexus_supercharged.xlsx'

# CRITICAL FIX 2: Ensure the directory exists without freezing on permissions
os.makedirs(output_dir, exist_ok=True)

print("Loading data...")
# Load the dataset
try:
    df = pd.read_csv(input_file)
except Exception as e:
    print(f"Error loading CSV: {e}")
    exit()

# CRITICAL FIX 3: Force date parsing to ignore errors instead of getting stuck in a loop
if 'Date' in df.columns:
    df['Date'] = pd.to_datetime(df['Date'], errors='coerce')

# --- 1. The "New CDO" Concentration Risk ---
print("\n--- Step 1: Concentration Risk ---")
plt.figure(figsize=(10, 6))
plt.plot(df['Date'], df['Mag7_Equal_Weight_Index'], label='Mag 7 Index', color='blue')
if 'SP500_Index_Close' in df.columns:
    plt.plot(df['Date'], df['SP500_Index_Close'], label='S&P 500', color='orange')
plt.title('Mag 7 vs S&P 500: Concentration Risk')
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(output_dir, '1_Concentration_Risk.png'))
plt.close() # Close memory, do NOT use plt.show()

# Correlation Matrix (Bulletproofed against text strings)
print("Calculating Correlation...")
# Only select numeric columns for correlation to prevent math crashes
numeric_df = df.select_dtypes(include=['float64', 'int64'])
corr_matrix = numeric_df.corr()

if 'Mag7_Index_Daily_Return_Pct' in df.columns and 'SP500_Index_Daily_Return_Pct' in df.columns:
    cor = df[['Mag7_Index_Daily_Return_Pct', 'SP500_Index_Daily_Return_Pct']].corr()
    print("Correlation between Mag 7 Daily Returns and S&P 500 Daily Returns:")
    print(cor)

# --- 2. The Canary in the Coal Mine (Macro Fragility) ---
print("\n--- Step 2: Yield Curve ---")
if 'Macro_Yield_Curve_Spread' in df.columns:
    inversions = df[df['Macro_Yield_Curve_Spread'] < 0]
    print(f"Number of days Yield Curve is inverted (Spread < 0): {len(inversions)}")

    plt.figure(figsize=(10, 6))
    plt.plot(df['Date'], df['Macro_Yield_Curve_Spread'], color='red')
    plt.axhline(0, color='black', linestyle='--') # Inversion line
    plt.title('Yield Curve Spread (Canary in the Coal Mine)')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '2_Yield_Curve.png'))
    plt.close()

# --- 3. Pricing the "Internal Hedge" (Volatility) ---
print("\n--- Step 3: Volatility ---")
if 'Volatility_VIX_Close' in df.columns and 'Mag7_Rolling_Vol_20d' in df.columns:
    fig, ax1 = plt.subplots(figsize=(10, 6))
    ax1.set_xlabel('Date')
    ax1.set_ylabel('VIX (Fear Gauge)', color='purple')
    ax1.plot(df['Date'], df['Volatility_VIX_Close'], label='VIX', color='purple')
    ax1.tick_params(axis='y', labelcolor='purple')

    ax2 = ax1.twinx()
    ax2.set_ylabel('Mag 7 Rolling Volatility (20d)', color='green')
    ax2.plot(df['Date'], df['Mag7_Rolling_Vol_20d'], label='Mag 7 Vol', color='green', alpha=0.7)
    ax2.tick_params(axis='y', labelcolor='green')

    plt.title('Market Volatility (VIX) vs Mag 7 Rolling Volatility')
    fig.tight_layout()
    plt.savefig(os.path.join(output_dir, '3_Volatility.png'))
    plt.close()

    print("Correlation between VIX and Mag 7 20d Rolling Volatility:")
    print(df[['Volatility_VIX_Close', 'Mag7_Rolling_Vol_20d']].corr())

# --- 4. Smart Money Rotation ---
print("\n--- Step 4: Smart Money Rotation ---")
if 'Gold_Futures_Close' in df.columns and 'Nvidia_Close' in df.columns and 'Mag7_Equal_Weight_Index' in df.columns:
    rot_cols = ['Gold_Futures_Close', 'Nvidia_Close', 'Mag7_Equal_Weight_Index']
    print("Correlation Output for Flight to Safety:")
    print(df[rot_cols].corr())

    fig, ax1 = plt.subplots(figsize=(10, 6))
    ax1.set_xlabel('Date')
    ax1.set_ylabel('Price/Index Value')
    ax1.plot(df['Date'], df['Gold_Futures_Close'], label='Gold Futures', color='goldenrod')
    ax1.plot(df['Date'], df['Mag7_Equal_Weight_Index'], label='Mag 7 Index', color='blue', alpha=0.6)
    ax1.tick_params(axis='y')

    ax2 = ax1.twinx()
    ax2.set_ylabel('Nvidia Close', color='green')
    ax2.plot(df['Date'], df['Nvidia_Close'], label='Nvidia', color='green', alpha=0.7)
    ax2.tick_params(axis='y', labelcolor='green')
    
    # Combining legends
    lines, labels = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax2.legend(lines + lines2, labels + labels2, loc='upper left')

    plt.title('Flight to Safety? Gold vs Tech Staples (Nvidia / Mag 7)')
    fig.tight_layout()
    plt.savefig(os.path.join(output_dir, '4_Smart_Money_Rotation.png'))
    plt.close()

# --- Excel Export ---
print("\nExporting data to Excel...")
try:
    with pd.ExcelWriter(output_excel, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Raw_Data', index=False)
        corr_matrix.to_excel(writer, sheet_name='EDA_Findings')
    print("Export Complete! Check the 'Antigravity Files' folder.")
except Exception as e:
    print(f"Excel export failed. Make sure the Excel file isn't open! Error: {e}")
