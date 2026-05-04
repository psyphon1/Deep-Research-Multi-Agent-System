import streamlit as st
from pipeline import run_search_pipeline
import time
import traceback

st.set_page_config(
    page_title="AI Research Agent",
    page_icon="🔍",
    layout="wide"
)

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.title("⚙️ Controls")

    topic = st.text_input("Research Topic", key="topic_input")

    run = st.button("🚀 Run Research")
    regenerate = st.button("🔁 Regenerate", disabled=not st.session_state.get("result"))
    clear = st.button("🧹 Clear All")

    st.markdown("---")
    st.caption("AI Research Agent v1.0")

# ---------------- STATE ----------------
if "result" not in st.session_state:
    st.session_state.result = None
if "current_topic" not in st.session_state:
    st.session_state.current_topic = ""

# ---------------- ACTIONS ----------------
if clear:
    st.session_state.result = None
    st.session_state.current_topic = ""
    st.rerun()

if run or regenerate:
    current_topic = st.session_state.get("topic_input", "").strip()
    if not current_topic:
        st.warning("Please enter a research topic")
    else:
        st.session_state.current_topic = current_topic
        with st.status("🔬 Running Research Pipeline...", expanded=True) as status:
            try:
                # Step 1: Search
                st.write("🔎 Searching the web for information...")
                time.sleep(0.5)

                # Step 2: Processing
                st.write("🧠 Analyzing and selecting sources...")
                time.sleep(0.5)

                start = time.time()
                result = run_search_pipeline(current_topic)
                st.session_state.result = result

                # Step 3: Writing
                st.write("✍️ Generating research report...")
                time.sleep(0.5)

                # Step 4: Review
                st.write("🧪 Reviewing and critiquing...")

                status.update(label="✅ Research Complete!", state="complete")
                st.success(f"Completed in {round(time.time()-start, 2)} seconds")

            except Exception as e:
                status.update(label="❌ Pipeline Failed", state="error")
                st.error(f"Research failed: {str(e)}")
                with st.expander("Error Details"):
                    st.code(traceback.format_exc())

# ---------------- MAIN UI ----------------
st.title("🔍 AI Research Agent")
st.markdown("Automated research report generation powered by AI")

if not st.session_state.result:
    st.info("Enter a research topic in the sidebar and click 'Run Research' to start.")
    st.markdown("""
    ### How it works:
    1. **Search**: Finds recent, reliable information on your topic
    2. **Analyze**: Selects the most relevant sources
    3. **Write**: Generates a structured research report
    4. **Review**: Provides constructive feedback on the report
    """)
else:
    r = st.session_state.result

    # Tabs for better organization
    tab1, tab2, tab3 = st.tabs(["📄 Report", "🧠 Review", "🔍 Raw Data"])

    with tab1:
        st.subheader(f"Research Report: {st.session_state.current_topic}")

        # Display report with better formatting
        st.markdown(r['report'])

        # Download options
        col1, col2 = st.columns(2)
        with col1:
            st.download_button(
                "📥 Download as Markdown",
                r["report"],
                file_name=f"research_report_{st.session_state.current_topic.replace(' ', '_')}.md",
                mime="text/markdown"
            )
        with col2:
            st.download_button(
                "📄 Download as Text",
                r["report"],
                file_name=f"research_report_{st.session_state.current_topic.replace(' ', '_')}.txt"
            )

    with tab2:
        st.subheader("Critic Review")
        st.markdown(r['feedback'])

        # Source info
        if r.get("picked_url"):
            st.markdown("**Primary Source:**")
            st.code(r["picked_url"], language=None)

    with tab3:
        st.subheader("Raw Research Data")

        with st.expander("🔎 Search Results", expanded=False):
            st.code(r["search_result"], language="text")

        if r.get("picked_url"):
            with st.expander("🔗 Selected Source", expanded=False):
                st.write("URL picked for deeper analysis:")
                st.code(r["picked_url"], language=None)

# ---------------- FOOTER ----------------
st.markdown("---")
st.caption("Built with Streamlit, LangChain, and Groq AI")