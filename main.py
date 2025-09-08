import streamlit as st
from datetime import date
import sys
import os

# Add utils to path

from utils.file_handler import load_file
from utils.data_processor import filter_by_date, calculate_metrics
from utils.visualizations import create_summary_charts,display_detailed_data

def main():
    st.set_page_config(
        page_title= "Transaction Dashboard",
        page_icon="💳",
        layout="wide"
    )

    st.title("💳 PYG Transaction Summary Dashboard")
    st.markdown("Upload the approved and declined transaction files to get key insights ✨")

    # side bar controls
    setup_sidebar()

    # get uploaded files and date range from session state
    approved_file = st.session_state.get("approved_file")
    declined_file= st.session_state.get("declined_file")
    start_date= st.session_state.get("start_date", date.today().replace(day=1))
    end_date= st.session_state.get("end_date", date.today())

    if approved_file or declined_file:
        process_and_display_data(approved_file, declined_file, start_date, end_date)
    else:
        st.info("Please upload at least one transaction file to get started")

        #show sample data format
        with st.expander("📃 Expected file format"):
            st.markdown("""
            Your CSV files should contain these columns:
            - **Transaction Date**: Date of the transaction
            - **Amount**: Transaction amount (can be formatted with commas)
            - **Customer Name**: Name of the customer
            - **Type**: Transaction type (Auth OK, Auth Rejected, etc.)
            - **Result Desc**: Description of the result
            - **Currency**: Transaction currency
            - **Reference**: Transaction reference
            """)

def setup_sidebar():
    """Setup sidebar controls"""

    st.sidebar.header("📆 Date Range Filter")
    col1, col2 = st.sidebar.columns(2)

    with col1:
        start_date= st.date_input("Start Date", value=date.today().replace(day=1), key="start_date")

    with col2:
        end_date = st.date_input("End Date", value=date.today(), key="end_date")

    st.sidebar.header("📂 Upload Transaction Files")
    approved_file = st.sidebar.file_uploader("Upload Approved Transactions CSV/XLSX", type=['csv','xlsx','xls'], key="approved_file",help="Upload your approved transactions CSV file")
    declined_file = st.sidebar.file_uploader("Upload Declined Transactions CSV/XLSX", type=['csv','xlsx','xls'], key="declined_file",help="Upload your declined transactions CSV file")

def process_and_display_data(approved_file, declined_file, start_date, end_date):
    """Process files and display results"""
    # Load and process data
    with st.spinner("🔄 Processing transaction files..."):
        approved_df = load_file(approved_file) if approved_file else None
        declined_df = load_file(declined_file) if declined_file else None
        
        if approved_df is None and declined_df is None:
            st.error("❌ Could not load any files. Please check your file format.")
            return
        
        # Filter by date range
        if approved_df is not None:
            approved_df = filter_by_date(approved_df, start_date, end_date)
        if declined_df is not None:
            declined_df = filter_by_date(declined_df, start_date, end_date)
    
    # Calculate and display metrics
    metrics = calculate_metrics(approved_df, declined_df)
    display_summary(metrics, start_date, end_date)
    
    # Show visualizations
    create_summary_charts(approved_df, declined_df, metrics)
    
    # Optional detailed data view
    st.checkbox("📊 Show Detailed Transaction Data")
    #if st.checkbox("📊 Show Detailed Transaction Data"):
        #display_detailed_data(approved_df, declined_df)

def display_summary(metrics, start_date, end_date):
    """Display summary metrics"""
    st.header(f"📈 Transaction Summary ({start_date} to {end_date})")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "✅ Approved Transactions", 
            f"{metrics['approved_count']:,}",
            help="Total number of successful transactions"
        )
        st.metric(
            "💰 Approved Amount", 
            f"R {metrics['approved_amount']:,.2f}",
            help="Total value of approved transactions in ZAR"
        )
    
    with col2:
        st.metric(
            "❌ Declined Transactions", 
            f"{metrics['declined_count']:,}",
            help="Total number of failed transactions"
        )
        st.metric(
            "💸 Declined Amount", 
            f"R {metrics['declined_amount']:,.2f}",
            help="Total value of declined transactions in ZAR"
        )
    
    with col3:
        st.metric(
            "📊 Approval Rate", 
            f"{metrics['approval_rate']:.1f}%",
            help="Percentage of successful transactions"
        )
        st.metric(
            "🎯 Success Rate (by Value)", 
            f"{metrics['success_rate_by_value']:.1f}%",
            help="Percentage of successful transaction value"
        )
    
    with col4:
        st.metric(
            "📈 Total Transactions", 
            f"{metrics['total_count']:,}",
            help="Total number of all transactions"
        )
        st.metric(
            "💎 Total Amount", 
            f"R {metrics['total_amount']:,.2f}",
            help="Total value of all transactions in ZAR"
        )

if __name__ == "__main__":
    main()