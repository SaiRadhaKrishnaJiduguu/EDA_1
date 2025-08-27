import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime


def create_repair_analysis_visualizations(file_path="cleaned_data.xlsx",sheet_name="Sheet1"):
    try:
        # Read the data
        df = pd.read_excel(file_path,sheet_name)

        # 1. Temporal Analysis (REPAIR_DATE & REPAIR_AGE)
        plt.figure(figsize=(12, 6))
        # Convert repair dates to months for better visualization
        df['REPAIR_MONTH'] = pd.to_datetime(df['REPAIR_DATE']).dt.to_period('M')
        repairs_by_month = df.groupby('REPAIR_MONTH').size()

        plt.plot(range(len(repairs_by_month)), repairs_by_month.values, marker='o')
        plt.xticks(range(len(repairs_by_month)), [str(x) for x in repairs_by_month.index], rotation=45)
        plt.title('Repair Trends Over Time')
        plt.xlabel('Month')
        plt.ylabel('Number of Repairs')
        plt.grid(True, linestyle='--', alpha=0.7)
        plt.tight_layout()
        plt.savefig('1_repair_trends.png')
        plt.close()

        # 2. Cost Analysis (TOTALCOST & LBRCOST)
        plt.figure(figsize=(10, 6))

        # Create box plots for cost distribution
        cost_data = [df['TOTALCOST'], df['LBRCOST']]
        plt.boxplot(cost_data, labels=['Total Cost', 'Labor Cost'])
        plt.title('Distribution of Repair Costs')
        plt.ylabel('Cost ($)')
        plt.grid(True, linestyle='--', alpha=0.7)
        plt.tight_layout()
        plt.savefig('2_cost_analysis.png')
        plt.close()

        # 3. Platform & Body Style Analysis
        plt.figure(figsize=(12, 6))

        # Create a grouped bar chart
        platform_body_counts = df.groupby(['PLATFORM', 'BODY_STYLE']).size().unstack()
        platform_body_counts.plot(kind='bar', stacked=True)
        plt.title('Vehicle Distribution by Platform and Body Style')
        plt.xlabel('Platform')
        plt.ylabel('Number of Repairs')
        plt.legend(title='Body Style', bbox_to_anchor=(1.05, 1), loc='upper left')
        plt.tight_layout()
        plt.savefig('3_platform_analysis.png')
        plt.close()

        # Additional insight: Average Cost by Platform
        plt.figure(figsize=(12, 6))
        platform_costs = df.groupby('PLATFORM')['TOTALCOST'].agg(['mean', 'count'])

        fig, ax1 = plt.subplots(figsize=(12, 6))

        # Plot average cost bars
        ax1.bar(range(len(platform_costs)), platform_costs['mean'], color='skyblue')
        ax1.set_xlabel('Platform')
        ax1.set_ylabel('Average Cost ($)', color='skyblue')
        ax1.tick_params(axis='y', labelcolor='skyblue')

        # Plot repair count line on secondary axis
        ax2 = ax1.twinx()
        ax2.plot(range(len(platform_costs)), platform_costs['count'], color='red', linewidth=2, marker='o')
        ax2.set_ylabel('Number of Repairs', color='red')
        ax2.tick_params(axis='y', labelcolor='red')

        plt.title('Platform Analysis: Average Cost vs Number of Repairs')
        plt.xticks(range(len(platform_costs)), platform_costs.index, rotation=45)
        plt.tight_layout()
        plt.savefig('4_platform_cost_analysis.png')
        plt.close()

        print("Analysis completed successfully!")
        print("\nGenerated visualizations:")
        print("1. repair_trends.png - Shows repair patterns over time")
        print("2. cost_analysis.png - Compares total and labor costs")
        print("3. platform_analysis.png - Shows distribution across platforms and body styles")
        print("4. platform_cost_analysis.png - Combines cost and frequency analysis by platform")

    except Exception as e:
        print(f"Error in analysis: {str(e)}")


def main():
    try:
        create_repair_analysis_visualizations()
        print("Data Visualizations completed successfully!")
    except Exception as e:
        print(f"Error during analysis: {str(e)}")


if __name__ == "__main__":
    main()