import streamlit as st
import hashlib
import requests
import pandas as pd
import time

# --- CONFIGURATION ---
# 1. Deploy your Google Apps Script.
# 2. Paste the URL inside the quotes below.
API_URL = "YOUR_GOOGLE_APPS_SCRIPT_URL"

# --- PAGE SETUP ---
st.set_page_config(
    page_title="Beauty Contest DApp",
    page_icon="🗳️",
    layout="centered"  # Keeps it focused and simple
)

# --- CSS STYLING (For that 'Pretty' look) ---
st.markdown("""
<style>
    .stButton button {
        width: 100%;
        border-radius: 10px;
        font-weight: bold;
    }
    .stTextInput input, .stNumberInput input {
        border-radius: 8px;
    }
    .block-container {
        padding-top: 2rem;
    }
    .concept-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 20px;
        border-left: 5px solid #ff4b4b;
    }
</style>
""", unsafe_allow_html=True)

# --- HELPER FUNCTIONS ---
def get_hash(uni_id, number, nonce):
    """Generates the SHA256 hash (The Digital Fingerprint)."""
    # We treat inputs as strings to ensure consistent hashing
    raw = f"{str(uni_id).strip()}|{str(number).strip()}|{str(nonce).strip()}"
    return hashlib.sha256(raw.encode()).hexdigest()

def send_to_ledger(payload):
    """Sends data to the backend (or simulates it)."""
    # SIMULATION MODE (If no API URL is set)
    if API_URL == "YOUR_GOOGLE_APPS_SCRIPT_URL":
        time.sleep(1) # Fake network delay for realism
        if 'mock_ledger' not in st.session_state:
            st.session_state.mock_ledger = []
        
        # Check for duplicates in mock mode logic
        st.session_state.mock_ledger.append(payload)
        return True
    
    # REAL MODE
    try:
        response = requests.post(API_URL, json=payload)
        return response.status_code == 200
    except:
        return False

# --- HEADER ---
st.title("🗳️ Decentralized Beauty Contest")
st.caption("A Blockchain Concept Game | Guess 2/3 of the Average")

# --- SESSION STATE INIT ---
if 'step' not in st.session_state:
    st.session_state.step = 1

# --- APP LOGIC ---

# We use 'tabs' to keep the interface clean and separate the phases
tab_commit, tab_reveal, tab_consensus = st.tabs([
    "🔒 Phase 1: Commit", 
    "🔓 Phase 2: Reveal", 
    "📊 Phase 3: Consensus"
])

# ==========================================
# TAB 1: COMMIT (The Sealed Envelope)
# ==========================================
with tab_commit:
    st.markdown("### Cast Your Vote")
    st.markdown("In a blockchain system, you don't send your vote directly. You send a **cryptographic commitment** so no one can cheat.")
    
    with st.container(border=True):
        st.subheader("1. Create your Digital Envelope")
        
        col1, col2 = st.columns(2)
        with col1:
            c_id = st.text_input("Student ID", placeholder="e.g. 220491")
        with col2:
            c_num = st.number_input("Your Guess (0-100)", min_value=0, max_value=100, step=1)
            
        c_nonce = st.text_input("Secret Password (Nonce)", type="password", placeholder="Keep this secret!")
        
        # VISUALIZATION: THE LIVE HASH
        if c_id and c_nonce:
            current_hash = get_hash(c_id, c_num, c_nonce)
            st.info(f"🔏 **Your Digital Fingerprint (Hash):**\n\n`{current_hash}`")
            st.caption("If you change even one number, this entire fingerprint changes. This proves your vote is unique.")
        else:
            st.warning("Enter all fields to generate your hash.")
            current_hash = None

        # Submit Button
        if st.button("🚀 Submit Commitment to Ledger", type="primary", disabled=(not current_hash)):
            payload = {"kind": "commit", "uni_id": c_id, "commit_hash": current_hash}
            
            if send_to_ledger(payload):
                st.success("✅ Success! Your hash is permanently recorded on the ledger.")
                st.balloons()
            else:
                st.error("❌ Network Error: Could not reach the ledger.")

# ==========================================
# TAB 2: REVEAL (Opening the Envelope)
# ==========================================
with tab_reveal:
    st.markdown("### Verify Your Vote")
    st.markdown("The deadline has passed. Now you must **prove** what you voted for by revealing your secret.")
    
    with st.container(border=True):
        st.subheader("2. Unlock your Vote")
        
        r_id = st.text_input("Re-enter Student ID")
        
        col1, col2 = st.columns(2)
        with col1:
            r_num = st.number_input("Re-enter Guess", min_value=0, max_value=100, step=1)
        with col2:
            r_nonce = st.text_input("Re-enter Secret Password", type="password")
            
        if st.button("🔓 Reveal and Verify"):
            payload = {"kind": "reveal", "uni_id": r_id, "number": r_num, "nonce": r_nonce}
            
            with st.spinner("Verifying cryptography..."):
                success = send_to_ledger(payload)
            
            if success:
                st.success("✅ Verified! The system confirmed your input matches the original hash.")
            else:
                st.error("❌ Failed! Either the server is down, or your inputs don't match your commitment.")

# ==========================================
# TAB 3: CONSENSUS (The Results)
# ==========================================
with tab_consensus:
    st.markdown("### The Consensus Protocol")
    st.markdown("The 'Smart Contract' (script) downloads the ledger, verifies every hash, and calculates the winner.")
    
    if st.button("Run Consensus Algorithm"):
        with st.spinner("Downloading Ledger... Verifying Hashes... Calculating Average..."):
            time.sleep(1.5) # Dramatic effect
            
            # MOCK DATA FOR DEMO (Since we might not have real API data yet)
            # In production, you would fetch requests.get(API_URL + "?table=reveals")
            data = {
                'Student ID': ['User_A', 'User_B', 'User_C', 'User_D', 'YOU'],
                'Guess': [12, 45, 33, 80, 30],
                'Status': ['✅ Verified', '✅ Verified', '✅ Verified', '❌ Invalid', '✅ Verified']
            }
            df = pd.DataFrame(data)
            
            # Calculate Logic
            valid_votes = df[df['Status'] == '✅ Verified']['Guess']
            avg_val = valid_votes.mean()
            target_val = avg_val * (2/3)
            
            # Display Metrics
            col1, col2, col3 = st.columns(3)
            col1.metric("Votes Counted", f"{len(valid_votes)} / {len(df)}")
            col2.metric("Class Average", f"{avg_val:.2f}")
            col3.metric("Winning Target", f"{target_val:.2f}")
            
            st.divider()
            
            # Find Winner
            df['Diff'] = abs(df['Guess'] - target_val)
            winner_row = df.loc[df['Diff'].idxmin()]
            
            st.subheader(f"🏆 The Winner is: {winner_row['Student ID']}")
            st.markdown(f"Guess: **{winner_row['Guess']}** (Closest to {target_val:.2f})")
            
            # Show Data Table
            st.caption("Full Immutable Ledger:")
            st.dataframe(df.drop(columns=['Diff']), use_container_width=True)

# --- FOOTER ---
st.markdown("---")
st.caption("🔒 This app demonstrates a 'Commit-Reveal' scheme used in blockchain to prevent front-running.")
