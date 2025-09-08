import pandas as pd
from datetime import datetime, date

def filter_by_date(df, start_date, end_date):
    """Filter DataFrame by date range using Transaction Date column"""
    if df is None or df.empty:
        return df
    
    if 'Transaction Date' not in df.columns:
        return df
    
    try:
        # Ensure dates are datetime objects
        if isinstance(start_date, date):
            start_date = datetime.combine(start_date, datetime.min.time())
        if isinstance(end_date, date):
            end_date = datetime.combine(end_date, datetime.max.time())
        
        # Filter the data
        mask = (df['Transaction Date'] >= start_date) & (df['Transaction Date'] <= end_date)
        filtered_df = df[mask].copy()
        
        return filtered_df
        
    except Exception as e:
        print(f"Error filtering by date: {e}")
        return df

def calculate_metrics(approved_df, declined_df):
    """Calculate comprehensive transaction metrics"""
    # Initialize metrics
    metrics = {
        'approved_count': 0,
        'declined_count': 0,
        'approved_amount': 0.0,
        'declined_amount': 0.0,
        'total_count': 0,
        'total_amount': 0.0,
        'approval_rate': 0.0,
        'success_rate_by_value': 0.0
    }
    
    # Calculate approved metrics
    if approved_df is not None and not approved_df.empty:
        metrics['approved_count'] = len(approved_df)
        metrics['approved_amount'] = get_total_amount(approved_df)
    
    # Calculate declined metrics
    if declined_df is not None and not declined_df.empty:
        metrics['declined_count'] = len(declined_df)
        metrics['declined_amount'] = get_total_amount(declined_df)
    
    # Calculate totals and rates
    metrics['total_count'] = metrics['approved_count'] + metrics['declined_count']
    metrics['total_amount'] = metrics['approved_amount'] + metrics['declined_amount']
    
    # Calculate approval rate by count
    if metrics['total_count'] > 0:
        metrics['approval_rate'] = (metrics['approved_count'] / metrics['total_count']) * 100
    
    # Calculate success rate by value
    if metrics['total_amount'] > 0:
        metrics['success_rate_by_value'] = (metrics['approved_amount'] / metrics['total_amount']) * 100
    
    return metrics

def get_total_amount(df):
    """Get total amount from DataFrame using the cleaned Amount column"""
    if df is None or df.empty:
        return 0.0
    
    # Use cleaned amount column if available
    if 'Amount_Clean' in df.columns:
        return df['Amount_Clean'].fillna(0).sum()
    
    # Fallback to original Amount column
    if 'Amount' in df.columns:
        try:
            # Try to clean and sum the original amount column
            amounts = df['Amount'].astype(str).str.replace(',', '').str.replace('R', '').str.strip()
            amounts = pd.to_numeric(amounts, errors='coerce').fillna(0)
            return amounts.sum()
        except:
            return 0.0
    
    return 0.0

def get_transaction_summary_by_day(approved_df, declined_df):
    """Get daily transaction summary for time series analysis"""
    daily_summary = []
    
    # Process approved transactions
    if approved_df is not None and not approved_df.empty:
        approved_daily = approved_df.groupby('Transaction_Day').agg({
            'Amount_Clean': 'sum',
            'TransID': 'count'
        }).reset_index()
        approved_daily['Type'] = 'Approved'
        approved_daily.columns = ['Date', 'Amount', 'Count', 'Type']
        daily_summary.append(approved_daily)
    
    # Process declined transactions
    if declined_df is not None and not declined_df.empty:
        declined_daily = declined_df.groupby('Transaction_Day').agg({
            'Amount_Clean': 'sum',
            'TransID': 'count'
        }).reset_index()
        declined_daily['Type'] = 'Declined'
        declined_daily.columns = ['Date', 'Amount', 'Count', 'Type']
        daily_summary.append(declined_daily)
    
    if daily_summary:
        return pd.concat(daily_summary, ignore_index=True)
    else:
        return pd.DataFrame()

def get_top_customers_analysis(approved_df, declined_df):
    """Analyze top customers by transaction volume and amount"""
    customer_analysis = []
    
    # Analyze approved customers
    if approved_df is not None and not approved_df.empty:
        approved_customers = approved_df.groupby('Customer Name').agg({
            'Amount_Clean': ['sum', 'count', 'mean'],
            'TransID': 'count'
        }).round(2)
        approved_customers.columns = ['Total_Amount', 'Transaction_Count', 'Avg_Amount', 'TransID_Count']
        approved_customers['Status'] = 'Approved'
        approved_customers = approved_customers.reset_index()
        customer_analysis.append(approved_customers)
    
    # Analyze declined customers
    if declined_df is not None and not declined_df.empty:
        declined_customers = declined_df.groupby('Customer Name').agg({
            'Amount_Clean': ['sum', 'count', 'mean'],
            'TransID': 'count'
        }).round(2)
        declined_customers.columns = ['Total_Amount', 'Transaction_Count', 'Avg_Amount', 'TransID_Count']
        declined_customers['Status'] = 'Declined'
        declined_customers = declined_customers.reset_index()
        customer_analysis.append(declined_customers)
    
    # Combine and return analysis
    if customer_analysis:
        combined_analysis = pd.concat(customer_analysis, ignore_index=True)
        
        # Sort by total amount descending
        combined_analysis = combined_analysis.sort_values('Total_Amount', ascending=False)
        
        # Add risk analysis columns
        combined_analysis['Risk_Level'] = combined_analysis.apply(
            lambda row: 'High Risk' if row['Status'] == 'Declined' and row['Transaction_Count'] > 3 
            else 'Medium Risk' if row['Status'] == 'Declined' 
            else 'Low Risk', axis=1
        )
        
        return combined_analysis
    else:
        return pd.DataFrame()

def get_transaction_trends_by_hour(approved_df, declined_df):
    """Analyze transaction patterns by hour of day"""
    hourly_trends = []
    
    # Process approved transactions by hour
    if approved_df is not None and not approved_df.empty:
        approved_hourly = approved_df.groupby('Transaction_Hour').agg({
            'Amount_Clean': ['sum', 'count', 'mean'],
            'TransID': 'count'
        }).round(2)
        approved_hourly.columns = ['Total_Amount', 'Transaction_Count', 'Avg_Amount', 'TransID_Count']
        approved_hourly['Status'] = 'Approved'
        approved_hourly = approved_hourly.reset_index()
        hourly_trends.append(approved_hourly)
    
    # Process declined transactions by hour
    if declined_df is not None and not declined_df.empty:
        declined_hourly = declined_df.groupby('Transaction_Hour').agg({
            'Amount_Clean': ['sum', 'count', 'mean'],
            'TransID': 'count'
        }).round(2)
        declined_hourly.columns = ['Total_Amount', 'Transaction_Count', 'Avg_Amount', 'TransID_Count']
        declined_hourly['Status'] = 'Declined'
        declined_hourly = declined_hourly.reset_index()
        hourly_trends.append(declined_hourly)
    
    if hourly_trends:
        return pd.concat(hourly_trends, ignore_index=True)
    else:
        return pd.DataFrame()

def get_failure_reasons_analysis(declined_df):
    """Analyze reasons for transaction failures"""
    if declined_df is None or declined_df.empty:
        return pd.DataFrame()
    
    # Analyze by Result Description
    failure_analysis = declined_df.groupby('Result Desc').agg({
        'Amount_Clean': ['sum', 'count', 'mean'],
        'TransID': 'count'
    }).round(2)
    
    failure_analysis.columns = ['Total_Failed_Amount', 'Failure_Count', 'Avg_Failed_Amount', 'TransID_Count']
    failure_analysis = failure_analysis.reset_index()
    failure_analysis = failure_analysis.sort_values('Failure_Count', ascending=False)
    
    # Calculate failure percentage
    total_failures = failure_analysis['Failure_Count'].sum()
    failure_analysis['Failure_Percentage'] = (failure_analysis['Failure_Count'] / total_failures * 100).round(2)
    
    return failure_analysis

def calculate_conversion_metrics(approved_df, declined_df):
    """Calculate detailed conversion and performance metrics"""
    metrics = {}
    
    # Basic counts and amounts
    approved_count = len(approved_df) if approved_df is not None and not approved_df.empty else 0
    declined_count = len(declined_df) if declined_df is not None and not declined_df.empty else 0
    approved_amount = get_total_amount(approved_df) if approved_df is not None else 0.0
    declined_amount = get_total_amount(declined_df) if declined_df is not None else 0.0
    
    total_count = approved_count + declined_count
    total_amount = approved_amount + declined_amount
    
    # Calculate rates
    metrics['approval_rate'] = (approved_count / total_count * 100) if total_count > 0 else 0.0
    metrics['decline_rate'] = (declined_count / total_count * 100) if total_count > 0 else 0.0
    metrics['success_rate_by_value'] = (approved_amount / total_amount * 100) if total_amount > 0 else 0.0
    
    # Calculate average transaction values
    metrics['avg_approved_amount'] = (approved_amount / approved_count) if approved_count > 0 else 0.0
    metrics['avg_declined_amount'] = (declined_amount / declined_count) if declined_count > 0 else 0.0
    
    # Revenue impact
    metrics['revenue_loss'] = declined_amount
    metrics['revenue_captured'] = approved_amount
    metrics['potential_revenue'] = total_amount
    
    return metrics

def get_daily_summary(approved_df, declined_df):
    """Get daily transaction summary for time series analysis"""
    daily_summary = []
    
    # Process approved transactions
    if approved_df is not None and not approved_df.empty and 'Transaction_Day' in approved_df.columns:
        approved_daily = approved_df.groupby('Transaction_Day').agg({
            'Amount_Clean': 'sum',
            'TransID': 'count'
        }).reset_index()
        approved_daily['Type'] = 'Approved'
        approved_daily.columns = ['Date', 'Amount', 'Count', 'Type']
        daily_summary.append(approved_daily)
    
    # Process declined transactions
    if declined_df is not None and not declined_df.empty and 'Transaction_Day' in declined_df.columns:
        declined_daily = declined_df.groupby('Transaction_Day').agg({
            'Amount_Clean': 'sum',
            'TransID': 'count'
        }).reset_index()
        declined_daily['Type'] = 'Declined'
        declined_daily.columns = ['Date', 'Amount', 'Count', 'Type']
        daily_summary.append(declined_daily)
    
    if daily_summary:
        combined_df = pd.concat(daily_summary, ignore_index=True)
        # Convert Date column to datetime for proper sorting
        combined_df['Date'] = pd.to_datetime(combined_df['Date'])
        return combined_df.sort_values('Date')
    else:
        return pd.DataFrame()