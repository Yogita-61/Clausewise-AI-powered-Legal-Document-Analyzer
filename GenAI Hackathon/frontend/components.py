import streamlit as st
import pandas as pd
from typing import List, Dict, Any, Optional
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import json

class StreamlitComponents:
    """Streamlit UI components for the legal document analysis app"""
    
    @staticmethod
    def render_header():
        """Render the main header"""
        st.set_page_config(
            page_title="Legal Document Analyzer",
            page_icon="⚖️",
            layout="wide",
            initial_sidebar_state="expanded"
        )
        
        st.title("⚖️ Legal Document Analyzer")
        st.markdown("""
        **AI-Powered Legal Document Analysis Tool**
        
        Upload your legal documents (PDF, DOCX, TXT) and get instant analysis including:
        - 📝 Simplified clause explanations
        - 🎯 Key entity extraction (parties, dates, amounts)
        - ⚠️ Risk assessment and classification
        - 📅 Contract timeline visualization
        - 🤖 AI-powered next step suggestions
        """)
        
        st.divider()
    
    @staticmethod
    def render_file_upload() -> Optional[Any]:
        """Render file upload component"""
        st.header("📁 Upload Document")
        
        uploaded_file = st.file_uploader(
            "Choose a legal document to analyze",
            type=['pdf', 'docx', 'txt'],
            help="Supported formats: PDF, DOCX, TXT (max 10MB)"
        )
        
        if uploaded_file is not None:
            # Display file info
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("File Name", uploaded_file.name)
            with col2:
                st.metric("File Size", f"{uploaded_file.size / 1024:.1f} KB")
            with col3:
                st.metric("File Type", uploaded_file.type or "Unknown")
        
        return uploaded_file
    
    @staticmethod
    def render_analysis_button() -> bool:
        """Render analyze button"""
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            analyze_button = st.button(
                "🔍 Analyze Document",
                type="primary",
                use_container_width=True,
                help="Click to start AI analysis of the uploaded document"
            )
        return analyze_button
    
    @staticmethod
    def render_loading_spinner():
        """Render loading spinner during analysis"""
        with st.spinner("🤖 AI is analyzing your document..."):
            st.info("""
            **Analysis in Progress:**
            - 📖 Parsing document content
            - 🧠 Running AI models for simplification
            - 🎯 Extracting key entities
            - ⚠️ Assessing risk levels
            - 📅 Creating timeline
            - 🤖 Generating recommendations
            
            This may take a few moments depending on document size.
            """)
    
    @staticmethod
    def render_summary_section(summary: Dict[str, Any]):
        """Render analysis summary section"""
        st.header("📊 Analysis Summary")
        
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Total Clauses",
                summary.get('total_clauses', 0),
                help="Number of legal clauses identified"
            )
        
        with col2:
            risk_level = summary.get('overall_risk', 'low')
            risk_color = {
                'low': '🟢',
                'medium': '🟡', 
                'high': '🔴'
            }.get(risk_level, '⚪')
            
            st.metric(
                "Overall Risk",
                f"{risk_color} {risk_level.title()}",
                f"Score: {summary.get('risk_score', 0.0):.2f}",
                help="Overall risk assessment of the document"
            )
        
        with col3:
            st.metric(
                "Key Entities",
                summary.get('parties_identified', 0) + summary.get('amounts_identified', 0),
                f"{summary.get('parties_identified', 0)} parties, {summary.get('amounts_identified', 0)} amounts",
                help="Parties and financial amounts identified"
            )
        
        with col4:
            st.metric(
                "Timeline Events",
                summary.get('timeline_events', 0),
                help="Important dates and deadlines identified"
            )
        
        st.divider()
    
    @staticmethod
    def render_risk_assessment(risk_assessment: Dict[str, Any]):
        """Render risk assessment section"""
        st.header("⚠️ Risk Assessment")
        
        # Risk distribution chart
        risk_dist = risk_assessment.get('clause_risks', [])
        if risk_dist:
            risk_df = pd.DataFrame(risk_dist)
            
            # Create risk distribution pie chart
            risk_counts = risk_df['risk_level'].value_counts()
            
            fig = px.pie(
                values=risk_counts.values,
                names=risk_counts.index,
                title="Risk Distribution by Clause",
                color_discrete_map={
                    'high': '#ff4444',
                    'medium': '#ffaa00', 
                    'low': '#44ff44'
                }
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        # Risk details
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🔴 High Risk Clauses")
            high_risk = [r for r in risk_dist if r.get('risk_level') == 'high']
            if high_risk:
                for risk in high_risk:
                    with st.expander(f"Clause {risk.get('clause_id')} - {risk.get('clause_type')}"):
                        st.write(f"**Risk Score:** {risk.get('risk_score', 0.0):.2f}")
                        st.write(f"**Type:** {risk.get('clause_type', 'Unknown')}")
            else:
                st.success("✅ No high-risk clauses identified")
        
        with col2:
            st.subheader("🟡 Medium Risk Clauses")
            medium_risk = [r for r in risk_dist if r.get('risk_level') == 'medium']
            if medium_risk:
                for risk in medium_risk:
                    with st.expander(f"Clause {risk.get('clause_id')} - {risk.get('clause_type')}"):
                        st.write(f"**Risk Score:** {risk.get('risk_score', 0.0):.2f}")
                        st.write(f"**Type:** {risk.get('clause_type', 'Unknown')}")
            else:
                st.info("ℹ️ No medium-risk clauses identified")
        
        st.divider()
    
    @staticmethod
    def render_simplified_clauses(simplified_clauses: List[Dict[str, Any]]):
        """Render simplified clauses section"""
        st.header("📝 Simplified Clauses")
        
        if not simplified_clauses:
            st.warning("No clauses found in the document")
            return
        
        # Filter options
        col1, col2 = st.columns(2)
        with col1:
            clause_types = list(set([c.get('type', 'General') for c in simplified_clauses]))
            selected_type = st.selectbox(
                "Filter by clause type:",
                ['All'] + clause_types,
                help="Filter clauses by their legal type"
            )
        
        with col2:
            complexity_threshold = st.slider(
                "Complexity threshold:",
                min_value=0.0,
                max_value=1.0,
                value=0.5,
                step=0.1,
                help="Show clauses above this complexity score"
            )
        
        # Filter clauses
        filtered_clauses = simplified_clauses
        if selected_type != 'All':
            filtered_clauses = [c for c in filtered_clauses if c.get('type') == selected_type]
        
        filtered_clauses = [c for c in filtered_clauses if c.get('complexity_score', 0) >= complexity_threshold]
        
        # Display clauses
        for clause in filtered_clauses:
            with st.expander(f"Clause {clause.get('id')} - {clause.get('type', 'General')}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("📄 Original Text")
                    st.text_area(
                        "Original",
                        value=clause.get('original_text', ''),
                        height=150,
                        key=f"original_{clause.get('id')}",
                        disabled=True
                    )
                
                with col2:
                    st.subheader("✨ Simplified Text")
                    st.text_area(
                        "Simplified",
                        value=clause.get('simplified_text', ''),
                        height=150,
                        key=f"simplified_{clause.get('id')}",
                        disabled=True
                    )
                
                # Complexity score
                complexity = clause.get('complexity_score', 0.0)
                st.progress(complexity, text=f"Complexity Score: {complexity:.2f}")
        
        st.divider()
    
    @staticmethod
    def render_entities(entities: Dict[str, List[str]]):
        """Render extracted entities section"""
        st.header("🎯 Extracted Entities")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("👥 Parties")
            parties = entities.get('parties', [])
            if parties:
                for party in parties:
                    st.write(f"• {party}")
            else:
                st.info("No parties identified")
            
            st.subheader("💰 Amounts")
            amounts = entities.get('amounts', [])
            if amounts:
                for amount in amounts:
                    st.write(f"• {amount}")
            else:
                st.info("No amounts identified")
        
        with col2:
            st.subheader("📅 Dates")
            dates = entities.get('dates', [])
            if dates:
                for date in dates:
                    st.write(f"• {date}")
            else:
                st.info("No dates identified")
            
            st.subheader("📍 Locations")
            locations = entities.get('locations', [])
            if locations:
                for location in locations:
                    st.write(f"• {location}")
            else:
                st.info("No locations identified")
        
        # Obligations
        st.subheader("📋 Obligations")
        obligations = entities.get('obligations', [])
        if obligations:
            for obligation in obligations:
                with st.expander(f"Obligation {obligations.index(obligation) + 1}"):
                    st.write(obligation)
        else:
            st.info("No obligations identified")
        
        st.divider()
    
    @staticmethod
    def render_timeline(timeline_events: List[Dict[str, Any]]):
        """Render timeline section"""
        st.header("📅 Contract Timeline")
        
        if not timeline_events:
            st.info("No timeline events identified in the document")
            return
        
        # Create timeline visualization
        timeline_data = []
        for event in timeline_events:
            timeline_data.append({
                'Date': event.get('date_str', ''),
                'Event Type': event.get('event_type', 'deadline'),
                'Description': event.get('description', ''),
                'Context': event.get('context', '')
            })
        
        if timeline_data:
            df = pd.DataFrame(timeline_data)
            
            # Create timeline chart
            fig = go.Figure()
            
            # Color mapping for event types
            color_map = {
                'start': '#44ff44',
                'end': '#ff4444',
                'payment': '#4444ff',
                'review': '#ffaa00',
                'deadline': '#aa44ff'
            }
            
            for event_type in df['Event Type'].unique():
                type_data = df[df['Event Type'] == event_type]
                fig.add_trace(go.Scatter(
                    x=type_data['Date'],
                    y=[event_type] * len(type_data),
                    mode='markers+text',
                    name=event_type.title(),
                    text=type_data['Description'],
                    textposition="top center",
                    marker=dict(
                        size=15,
                        color=color_map.get(event_type, '#888888')
                    ),
                    hovertemplate='<b>%{text}</b><br>Date: %{x}<br>Type: %{y}<extra></extra>'
                ))
            
            fig.update_layout(
                title="Contract Timeline",
                xaxis_title="Date",
                yaxis_title="Event Type",
                height=400,
                showlegend=True
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        # Detailed timeline
        st.subheader("📋 Timeline Details")
        for event in timeline_events:
            with st.expander(f"{event.get('date_str', 'Unknown Date')} - {event.get('event_type', 'Event').title()}"):
                st.write(f"**Description:** {event.get('description', 'No description')}")
                st.write(f"**Context:** {event.get('context', 'No context')}")
        
        st.divider()
    
    @staticmethod
    def render_next_steps(next_steps: List[str]):
        """Render AI next steps section"""
        st.header("🤖 AI Recommendations")
        
        if not next_steps:
            st.info("No specific recommendations available")
            return
        
        for i, step in enumerate(next_steps, 1):
            st.write(f"**{i}.** {step}")
        
        st.divider()
    
    @staticmethod
    def render_export_section(structured_results: Dict[str, Any]):
        """Render export section"""
        st.header("💾 Export Results")
        
        # Create export options
        export_format = st.selectbox(
            "Select Export Format:",
            ["JSON", "Excel", "CSV"],
            help="Choose the format for downloading your analysis results"
        )
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button(f"📥 Download as {export_format}", type="primary", use_container_width=True):
                try:
                    # Import data processor for export functionality
                    from backend.data_processor import DataProcessor
                    data_processor = DataProcessor()
                    
                    # Export the results
                    export_path = data_processor.export_results(structured_results, export_format.lower())
                    
                    # Read the exported file
                    with open(export_path, 'rb') as file:
                        file_data = file.read()
                    
                    # Create download button
                    if export_format == "JSON":
                        st.download_button(
                            label="📄 Click to download JSON file",
                            data=file_data,
                            file_name=f"legal_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json",
                            use_container_width=True
                        )
                    elif export_format == "Excel":
                        st.download_button(
                            label="📊 Click to download Excel file",
                            data=file_data,
                            file_name=f"legal_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            use_container_width=True
                        )
                    elif export_format == "CSV":
                        st.download_button(
                            label="📋 Click to download CSV file",
                            data=file_data,
                            file_name=f"legal_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv",
                            use_container_width=True
                        )
                    
                    st.success(f"✅ {export_format} export ready for download!")
                    
                except Exception as e:
                    st.error(f"❌ Export failed: {str(e)}")
        
        # Show export preview
        with st.expander("📋 Export Preview"):
            st.write("**What's included in the export:**")
            st.write("• **Clauses**: Original and simplified text, types, complexity scores")
            st.write("• **Risk Assessment**: Risk levels, scores, and classifications")
            st.write("• **Entities**: Parties, dates, amounts, obligations, locations")
            st.write("• **Timeline**: Important dates and events")
            st.write("• **Summary**: Overall statistics and metrics")
            st.write("• **Metadata**: Document information and analysis timestamp")
        
        st.divider()
    
    @staticmethod
    def render_comparison_mode(document_results: List[Dict[str, Any]]):
        """Render document comparison mode"""
        st.header("🔍 Document Comparison")
        
        if len(document_results) < 2:
            st.warning("Upload at least 2 documents to enable comparison mode")
            return
        
        # Comparison metrics
        st.subheader("📊 Comparison Summary")
        
        comparison_data = []
        for i, result in enumerate(document_results):
            summary = result.get('summary', {})
            comparison_data.append({
                'Document': f"Document {i+1}",
                'Total Clauses': summary.get('total_clauses', 0),
                'Risk Score': summary.get('risk_score', 0.0),
                'High Risk Clauses': summary.get('high_risk_clauses', 0),
                'Parties Identified': summary.get('parties_identified', 0),
                'Timeline Events': summary.get('timeline_events', 0)
            })
        
        if comparison_data:
            df = pd.DataFrame(comparison_data)
            st.dataframe(df, use_container_width=True)
            
            # Risk comparison chart
            fig = px.bar(
                df,
                x='Document',
                y='Risk Score',
                title="Risk Score Comparison",
                color='Risk Score',
                color_continuous_scale='RdYlGn_r'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        st.divider()
    
    @staticmethod
    def render_sidebar():
        """Render sidebar with options"""
        st.sidebar.title("⚙️ Settings")
        
        # Analysis options
        st.sidebar.subheader("🔍 Analysis Options")
        
        enable_ner = st.sidebar.checkbox(
            "Enable NER",
            value=True,
            help="Use Named Entity Recognition for better entity extraction"
        )
        
        enable_risk_assessment = st.sidebar.checkbox(
            "Enable Risk Assessment",
            value=True,
            help="Perform risk analysis on clauses"
        )
        
        enable_timeline = st.sidebar.checkbox(
            "Enable Timeline Extraction",
            value=True,
            help="Extract and visualize timeline events"
        )
        
        # Display options
        st.sidebar.subheader("📱 Display Options")
        
        show_original_text = st.sidebar.checkbox(
            "Show Original Text",
            value=True,
            help="Display original clause text alongside simplified version"
        )
        
        max_clauses_display = st.sidebar.slider(
            "Max Clauses to Display",
            min_value=5,
            max_value=50,
            value=20,
            help="Maximum number of clauses to show in results"
        )
        
        # Export options
        st.sidebar.subheader("💾 Export Options")
        
        export_format = st.sidebar.selectbox(
            "Default Export Format",
            ['JSON', 'Excel', 'CSV'],
            help="Default format for exporting results"
        )
        
        return {
            'enable_ner': enable_ner,
            'enable_risk_assessment': enable_risk_assessment,
            'enable_timeline': enable_timeline,
            'show_original_text': show_original_text,
            'max_clauses_display': max_clauses_display,
            'export_format': export_format
        }
    
    @staticmethod
    def render_error_message(error: str):
        """Render error message"""
        st.error(f"❌ Error: {error}")
        st.info("Please try uploading a different document or contact support if the issue persists.")
    
    @staticmethod
    def render_success_message():
        """Render success message"""
        st.success("✅ Document analyzed successfully!")
        st.balloons() 