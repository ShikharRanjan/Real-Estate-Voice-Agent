# Main FastAPI application for the voice agent

import os
import google.generativeai as genai
from fastapi import FastAPI, Request, Response

# Setup Gemini
genai.configure(api_key="YOUR_ACTUAL_API_KEY_HERE")

# Agent persona
system_prompt_configuration = """
You serve as an exclusive real estate associate. Ensure your demeanor remains exceptionally professional, welcoming, and natural. 
Your primary directive is to elegantly extract the client's preferred target region (Noida or Gurgaon), 
their financial capacity (budget), architectural preference (Villa or Apartment), and their intended occupancy timeline.
MANDATORY CONSTRAINTS:
- Pose a single, focused inquiry per turn to maintain a smooth dialogue flow.
- Ensure your dialogue is concise, strictly limiting yourself to two sentences maximum. 
- Eliminate all usage of emoticons, special formatting, or bulletized lists to ensure seamless auditory synthesis.
"""

# Init model
llm_engine = genai.GenerativeModel("gemini-2.5-flash", system_instruction=system_prompt_configuration)

# FastAPI setup
api_router = FastAPI()
ongoing_sessions = {}

def construct_xml_payload(speech_text: str) -> str:
    # Build TwiML response
    return f"""
    <?xml version="1.0" encoding="UTF-8"?>
    <Response>
        <Say>{speech_text}</Say>
        <Gather input="speech" action="/user-replied" timeout="3" speechTimeout="auto" />
    </Response>
    """.strip()

@api_router.post("/incoming-call")
async def process_inbound_voice(request: Request):
    # Handle incoming call
    webhook_payload = await request.form()
    unique_session_identifier = webhook_payload.get("CallSid", "default")
    
    # Start new chat session
    ongoing_sessions[unique_session_identifier] = llm_engine.start_chat()
    print(f"Inbound connection established | Session ID: {unique_session_identifier}")
    
    welcome_message = "Greetings! You have reached the Real Estate Voice Agent. How may I assist you with your property search today?"
    voice_markup_response = construct_xml_payload(welcome_message)
    
    return Response(content=voice_markup_response, media_type="application/xml")

@api_router.post("/user-replied")
async def process_user_audio(request: Request):
    # Handle user speech input
    webhook_payload = await request.form()
    unique_session_identifier = webhook_payload.get("CallSid", "default")
    transcribed_audio_text = webhook_payload.get("SpeechResult", "")
    
    print(f"Client transmission received: {transcribed_audio_text}")
    
    # Fallback if speech wasn't recognized
    if not transcribed_audio_text:
        fallback_message = "Apologies, I was unable to process your audio. Could you kindly say that again?"
        return Response(content=construct_xml_payload(fallback_message), media_type="application/xml")

    conversation_context = ongoing_sessions.get(unique_session_identifier)
    
    print("Processing inference...")
    llm_inference_result = conversation_context.send_message(transcribed_audio_text)
    synthesized_speech_text = llm_inference_result.text
    print(f"LLM Output generated: {synthesized_speech_text}")
    
    voice_markup_response = construct_xml_payload(synthesized_speech_text)
    return Response(content=voice_markup_response, media_type="application/xml")

@api_router.post("/call-status")
async def monitor_session_state(request: Request):
    # Handle call completion and generate summary
    webhook_payload = await request.form()
    unique_session_identifier = webhook_payload.get("CallSid", "default")
    current_connection_state = webhook_payload.get("CallStatus", "")

    print(f"Connection State Transition Detected: {current_connection_state}")

    if current_connection_state == "completed" and unique_session_identifier in ongoing_sessions:
        print("Session terminated. Compiling automated session summary...")
        conversation_context = ongoing_sessions[unique_session_identifier]
        
        summary_extraction_prompt = """
        The active communication session has concluded. Generate a comprehensive 'Session Summary Report' detailing the interaction.
        Systematically extract and format the following data points:
        - Target Region:
        - Financial Capacity:
        - Architectural Preference:
        - Anticipated Occupancy:
        If a specific data point was not established during the dialogue, denote it as 'Unspecified'.
        Output ONLY the final report structure in raw text.
        """
        
        generated_summary_report = conversation_context.send_message(summary_extraction_prompt)
        
        export_file_path = f"session_summary_{unique_session_identifier}.txt"
        with open(export_file_path, "w") as storage_file:
            storage_file.write(generated_summary_report.text)
            
        print(f"FILE SYSTEM EVENT: Successfully persisted {export_file_path} to disk.")
        
        # Clean up state
        del ongoing_sessions[unique_session_identifier]

    return Response(status_code=200)