import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd

def create_summary_charts(approved_df, declined_df, metrics):
    """Create comprehensive visualization charts"""
    
    if metrics['total_count'] == 0:
        st.warning("No data available for visualization.")
        return
    
    # Create tabs for different chart categories
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "👥 Customers", "⏰ Time Analysis", "❌ Failure Analysis"])
    
    with tab1:
        create_overview_charts(metrics)
    
    #with tab2:
        #create_customer_analysis_charts(approved_df, declined_df)
    
    #with tab3:
        #create_time_analysis_charts(approved_df, declined_df)
    
    with tab4:
        create_failure_analysis_charts(declined_df)

def create_overview_charts(metrics):
    """Create overview charts for transaction summary"""
    col1, col2 = st.columns(2)
    
    with col1:
        # Transaction Count Pie Chart
        fig_count = px.pie(
            values=[metrics['approved_count'], metrics['declined_count']],
            names=['Approved', 'Declined'],
            title="Transaction Distribution by Count",
            color_discrete_map={'Approved': '#00CC96', 'Declined': '#FF6B6B'},
            hole=0.4
        )
        fig_count.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_count, use_container_width=True)
    
    with col2:
        # Transaction Amount Bar Chart
        fig_amount = go.Figure(data=[
            go.Bar(
                name='Approved', 
                x=['Transaction Value'], 
                y=[metrics['approved_amount']], 
                marker_color='#00CC96',
                text=[f"R {metrics['approved_amount']:,.0f}"],
                textposition='auto'
            ),
            go.Bar(
                name='Declined', 
                x=['Transaction Value'], 
                y=[metrics['declined_amount']], 
                marker_color='#FF6B6B',
                text=[f"R {metrics['declined_amount']:,.0f}"],
                textposition='auto'
            )
        ])
        fig_amount.update_layout(
            title="Transaction Value Distribution",
            barmode='group',
            yaxis_title="Amount (ZAR)"
        )
        st.plotly_chart(fig_amount, use_container_width=True)

"""def create_customer_analysis_charts(approved_df, declined_df):
    #Create customer-focused analysis charts
    from utils.data_processor import get_top_customers_analysis
    
    customer_data = get_top_customers_analysis(approved_df, declined_df)
    
    if not customer_data.empty:
        col1, col2 = st.columns(2)
        
        with col1:
            # Top customers by transaction amount
            top_customers = customer_data.nlargest(10, 'Total_Amount')
            fig_customers = px.bar(
                top_customers,
                x='Total_Amount',
                y='Customer Name',
                color='Status',
                title="Top 10 Customers by Transaction Amount",
                color_discrete_map={'Approved': '#00CC96', 'Declined': '#FF6B6B'},
                orientation='h'
            )
            fig_customers.update_layout(height=500)
            st.plotly_chart(fig_customers, use_container_width=True)
        
        with col2:
            # Customer risk analysis
            risk_summary = customer_data.groupby(['Status', 'Risk_Level']).size().reset_index(name='Count')
            fig_risk = px.sunburst(
                risk_summary,
                path=['Status', 'Risk_Level'],
                values='Count',
                title="Customer Risk Distribution"
            )
            st.plotly_chart(fig_risk, use_container_width=True)
        
        # Detailed customer table
        st.subheader("📋 Detailed Customer Analysis")
        st.dataframe(customer_data, use_container_width=True)"""

"""def create_time_analysis_charts(approved_df, declined_df):
    Create time-based analysis charts
    from utils.data_processor import get_daily_summary, get_transaction_trends_by_hour
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Daily trends
        daily_data = get_daily_summary(approved_df, declined_df)
        if not daily_data.empty:
            fig_daily = px.line(
                daily_data,
                x='Date',
                y='Amount',
                color='Type',
                title="Daily Transaction Trends",
                color_discrete_map={'Approved': '#00CC96', 'Declined': '#FF6B6B'}
            )
            st.plotly_chart(fig_daily, use_container_width=True)
    
    with col2:
        # Hourly patterns
        hourly_data = get_transaction_trends_by_hour(approved_df, declined_df)
        if not hourly_data.empty:
            fig_hourly = px.bar(
                hourly_data,
                x='Transaction_Hour',
                y='Transaction_Count',
                color='Status',
                title="Transaction Patterns by Hour",
                color_discrete_map={'Approved': '#00CC96', 'Declined': '#FF6B6B'}
            )
            st.plotly_chart(fig_hourly, use_container_width=True)"""

def create_failure_analysis_charts(declined_df):
    """Create failure analysis charts"""
    from utils.data_processor import get_failure_reasons_analysis
    
    failure_data = get_failure_reasons_analysis(declined_df)
    
    if not failure_data.empty:
        col1, col2 = st.columns(2)
        
        with col1:
            # Failure reasons pie chart
            fig_failures = px.pie(
                failure_data.head(8),  # Top 8 failure reasons
                values='Failure_Count',
                names='Result Desc',
                title="Top Failure Reasons"
            )
            st.plotly_chart(fig_failures, use_container_width=True)
        
        with col2:
            # Failure impact by amount
            fig_impact = px.bar(
                failure_data.head(10),
                x='Total_Failed_Amount',
                y='Result Desc',
                title="Financial Impact by Failure Reason",
                orientation='h'
            )
            fig_impact.update_layout(height=500)
            st.plotly_chart(fig_impact, use_container_width=True)
        
        # Detailed failure analysis table
        st.subheader("📋 Detailed Failure Analysis")
        st.dataframe(failure_data, use_container_width=True)

def display_detailed_data(approved_df, declined_df):
    """Display detailed transaction data with enhanced formatting"""
    st.header("📋 Detailed Transaction Data")
    
    tab1, tab2 = st.tabs(["✅ Approved Transactions", "❌ Declined Transactions"])
    
    with tab1:
        if approved_df is not None and not approved_df.empty:
            st.subheader(f"Approved Transactions ({len(approved_df)} records)")
            
            # Add filters
            col1, col2 = st.columns(2)
            with col1:
                customers = ['All'] + list(approved_df['Customer Name'].unique())
                selected_customer = st.selectbox("Filter by Customer", customers, key="approved_customer")
            
            with col2:
                min_amount = st.number_input("Minimum Amount", value=0.0, key="approved_min_amount")
            
            # Apply filters
            filtered_df = approved_df.copy()
            if selected_customer != 'All':
                filtered_df = filtered_df[filtered_df['Customer Name'] == selected_customer]
            if min_amount > 0:
                filtered_df = filtered_df[filtered_df['Amount_Clean'] >= min_amount]
            
            # Display filtered data
            st.dataframe(filtered_df, use_container_width=True)
            
            # Download button
            csv = filtered_df.to_csv(index=False)
            st.download_button(
                "📥 Download Approved Data",
                csv,
                "approved_transactions_filtered.csv",
                "text/csv"
            )
        else:
            st.info("No approved transactions data available.")
    
    with tab2:
        if declined_df is not None and not declined_df.empty:
            st.subheader(f"Declined Transactions ({len(declined_df)} records)")
            
            # Add filters
            col1, col2 = st.columns(2)
            with col1:
                customers = ['All'] + list(declined_df['Customer Name'].unique())
                selected_customer = st.selectbox("Filter by Customer", customers, key="declined_customer")
            
            with col2:
                reasons = ['All'] + list(declined_df['Result Desc'].unique())
                selected_reason = st.selectbox("Filter by Failure Reason", reasons, key="declined_reason")
            
            # Additional filters
            col3, col4 = st.columns(2)
            with col3:
                min_amount = st.number_input("Minimum Amount", value=0.0, key="declined_min_amount")
            
            with col4:
                result_codes = ['All'] + list(declined_df['Result Code'].astype(str).unique())
                selected_code = st.selectbox("Filter by Result Code", result_codes, key="declined_code")
            
            # Apply filters
            filtered_df = declined_df.copy()
            if selected_customer != 'All':
                filtered_df = filtered_df[filtered_df['Customer Name'] == selected_customer]
            if selected_reason != 'All':
                filtered_df = filtered_df[filtered_df['Result Desc'] == selected_reason]
            if min_amount > 0:
                filtered_df = filtered_df[filtered_df['Amount_Clean'] >= min_amount]
            if selected_code != 'All':
                filtered_df = filtered_df[filtered_df['Result Code'].astype(str) == selected_code]
            
            # Display summary of filtered data
            if len(filtered_df) != len(declined_df):
                st.info(f"Showing {len(filtered_df)} of {len(declined_df)} declined transactions")
            
            # Display filtered data
            st.dataframe(filtered_df, use_container_width=True)
            
            # Download button
            csv = filtered_df.to_csv(index=False)
            st.download_button(
                "📥 Download Declined Data",
                csv,
                "declined_transactions_filtered.csv",
                "text/csv"
            )
            
            # Additional insights for declined transactions
            if not filtered_df.empty:
                with st.expander("🔍 Decline Analysis Insights"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write("**Top Failure Reasons:**")
                        failure_counts = filtered_df['Result Desc'].value_counts().head(5)
                        for reason, count in failure_counts.items():
                            percentage = (count / len(filtered_df)) * 100
                            st.write(f"• {reason}: {count} ({percentage:.1f}%)")
                    
                    with col2:
                        st.write("**Most Affected Customers:**")
                        customer_counts = filtered_df['Customer Name'].value_counts().head(5)
                        for customer, count in customer_counts.items():
                            total_amount = filtered_df[filtered_df['Customer Name'] == customer]['Amount_Clean'].sum()
                            st.write(f"• {customer}: {count} transactions (R {total_amount:,.2f})")
        else:
            st.info("No declined transactions data available.")