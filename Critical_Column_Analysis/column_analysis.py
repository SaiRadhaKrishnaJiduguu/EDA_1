import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Any
import warnings

class DataAnalyzer:
    def __init__(self, file_path: str):
        """Initialize the analyzer with the dataset."""
        self.df = pd.read_excel(file_path, engine='openpyxl')

        # Define business critical columns and their significance
        self.business_critical_columns = {
            'CUSTOMER_VERBATIM': 'Customer feedback and issue description',
            'CAUSAL_PART_NM': 'Identifies problematic parts for quality control',
            'REPAIR_DATE': 'Temporal analysis of repairs',
            'REPAIR_AGE': 'Vehicle age at repair for warranty analysis',
            'KM': 'Mileage analysis for durability studies',
            'TOTALCOST': 'Financial impact analysis',
            'ENGINE': 'Engine type impact analysis',
            'PLATFORM': 'Platform-specific issue analysis',
            'LINE_SERIES': 'Model series analysis',
            'VEH_TEST_GRP': 'Vehicle test group categorization'
        }

    def analyze_distributions(self) -> pd.DataFrame:
        """
        Analyze distributions with structured output
        Returns: DataFrame with distribution statistics
        """
        print("\nAnalyzing Distributions...")
        distribution_data = []

        for column in self.df.columns:
            stats = {}
            stats['Column_Name'] = column
            stats['Data_Type'] = str(self.df[column].dtype)
            stats['Missing_Values'] = self.df[column].isnull().sum()
            stats['Missing_Percentage'] = (self.df[column].isnull().sum() / len(self.df)) * 100
            stats['Unique_Values'] = self.df[column].nunique()

            if self.df[column].dtype in ['int64', 'float64']:
                # Numerical column statistics
                stats.update({
                    'Mean': self.df[column].mean(),
                    'Median': self.df[column].median(),
                    'Std_Dev': self.df[column].std(),
                    'Min': self.df[column].min(),
                    'Max': self.df[column].max(),
                    'Distribution_Type': 'Numerical'
                })
            else:
                # Categorical column statistics
                value_counts = self.df[column].value_counts()
                stats.update({
                    'Most_Common': value_counts.index[0] if not value_counts.empty else None,
                    'Most_Common_Count': value_counts.iloc[0] if not value_counts.empty else 0,
                    'Distribution_Type': 'Categorical'
                })

            distribution_data.append(stats)

        return pd.DataFrame(distribution_data)

    def analyze_stakeholder_significance(self) -> pd.DataFrame:
        """
        Analyze significance for different stakeholders
        Returns: DataFrame with stakeholder significance analysis
        """
        print("\nAnalyzing Stakeholder Significance...")
        significance_data = []

        # Define stakeholder categories
        stakeholders = {
            'Quality_Control': ['CAUSAL_PART_NM', 'CUSTOMER_VERBATIM', 'VEH_TEST_GRP'],
            'Financial': ['TOTALCOST', 'REPORTING_COST', 'LBRCOST'],
            'Warranty': ['REPAIR_AGE', 'KM', 'REPAIR_DATE'],
            'Engineering': ['ENGINE', 'TRANSMISSION', 'PLATFORM'],
            'Dealership': ['DEALER_NAME', 'DEALER_REGION', 'REPAIR_DLR_CITY'],
            'Manufacturing': ['PLANT', 'BUILD_COUNTRY', 'ENGINE_SOURCE_PLANT']
        }

        for column in self.df.columns:
            significance = {
                'Column_Name': column,
                'Data_Completeness': ((len(self.df) - self.df[column].isnull().sum()) / len(self.df)) * 100,
                'Unique_Values': self.df[column].nunique(),
            }

            # Determine stakeholder relevance
            relevant_stakeholders = []
            for stakeholder, columns in stakeholders.items():
                if column in columns:
                    relevant_stakeholders.append(stakeholder)
            significance['Primary_Stakeholders'] = ', '.join(
                relevant_stakeholders) if relevant_stakeholders else 'Support'

            # Business impact assessment
            if column in self.business_critical_columns:
                significance['Business_Criticality'] = 'High'
                significance['Business_Context'] = self.business_critical_columns[column]
            else:
                significance['Business_Criticality'] = 'Support'
                significance['Business_Context'] = 'Supporting data field'

            # Data quality metrics
            significance['Data_Quality_Issues'] = self.identify_data_quality_issues(column)
            significance['Recommendation'] = self.generate_recommendation(significance)

            significance_data.append(significance)

        return pd.DataFrame(significance_data)

    def identify_data_quality_issues(self, column: str) -> str:
        """Identify data quality issues for a given column"""
        issues = []

        # Check for missing values
        missing_pct = (self.df[column].isnull().sum() / len(self.df)) * 100
        if missing_pct > 5:
            issues.append(f"High missing values ({missing_pct:.1f}%)")

        # Check for inconsistent formatting (for string columns)
        if self.df[column].dtype == 'object':
            if self.df[column].str.contains(r'[^A-Za-z0-9\s\-_.,]', na=False).any():
                issues.append("Inconsistent formatting")

        # Check for outliers (for numeric columns)
        if self.df[column].dtype in ['int64', 'float64']:
            Q1 = self.df[column].quantile(0.25)
            Q3 = self.df[column].quantile(0.75)
            IQR = Q3 - Q1
            outlier_pct = ((self.df[column] < (Q1 - 1.5 * IQR)) |
                           (self.df[column] > (Q3 + 1.5 * IQR))).mean() * 100
            if outlier_pct > 5:
                issues.append(f"Contains outliers ({outlier_pct:.1f}%)")

        return '; '.join(issues) if issues else "No significant issues"

    def generate_recommendation(self, significance: Dict) -> str:
        """Generate recommendations based on significance analysis"""
        recommendations = []

        if significance['Data_Completeness'] < 95:
            recommendations.append("Improve data collection completeness")

        if 'Inconsistent formatting' in significance['Data_Quality_Issues']:
            recommendations.append("Standardize data format")

        if 'Contains outliers' in significance['Data_Quality_Issues']:
            recommendations.append("Review outlier handling process")

        if significance['Business_Criticality'] == 'High' and significance['Data_Completeness'] < 98:
            recommendations.append("Priority for data quality improvement")

        return '; '.join(recommendations) if recommendations else "Maintain current standards"

    def generate_report(self, output_file: str = 'analysis_report.xlsx'):
        """Generate comprehensive analysis report"""
        print("\nGenerating Analysis Report...")

        # Get distribution and significance analysis
        distribution_df = self.analyze_distributions()
        significance_df = self.analyze_stakeholder_significance()

        # Create Excel writer
        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            # Write distribution analysis
            distribution_df.to_excel(writer, sheet_name='Distributions', index=False)

            # Write stakeholder significance
            significance_df.to_excel(writer, sheet_name='Stakeholder_Significance', index=False)

            # Create summary sheet
            summary_data = []
            for column in self.df.columns:
                dist_row = distribution_df[distribution_df['Column_Name'] == column].iloc[0]
                sig_row = significance_df[significance_df['Column_Name'] == column].iloc[0]

                summary = {
                    'Column_Name': column,
                    'Business_Criticality': sig_row['Business_Criticality'],
                    'Primary_Stakeholders': sig_row['Primary_Stakeholders'],
                    'Data_Completeness': sig_row['Data_Completeness'],
                    'Data_Quality_Issues': sig_row['Data_Quality_Issues'],
                    'Recommendation': sig_row['Recommendation']
                }
                summary_data.append(summary)

            pd.DataFrame(summary_data).to_excel(writer, sheet_name='Executive_Summary', index=False)

        print(f"Analysis report saved to {output_file}")


def main():
    try:
        # Initialize analyzer
        analyzer = DataAnalyzer("cleaned_data.xlsx")

        # Generate report
        analyzer.generate_report("stakeholder_analysis_report.xlsx")

        print("Analysis completed successfully!")

    except Exception as e:
        print(f"Error during analysis: {str(e)}")


if __name__ == "__main__":
    main()