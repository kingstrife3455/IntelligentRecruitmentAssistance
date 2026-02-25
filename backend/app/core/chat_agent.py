from app.core.llm import get_gemini_flash
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

def ask_candidate_question(anonymized_cv: str, question: str) -> str:
    """
    Acts as an HR Assistant answering specific questions about a candidate.
    Answers are based ONLY on the provided anonymized CV.
    """
    llm = get_gemini_flash()
    parser = StrOutputParser()
    
    prompt = ChatPromptTemplate.from_template(
        """You are a helpful HR Assistant.
        Your task is to answer questions from a hiring manager about a candidate.
        You MUST base your answers STRICTLY on the provided Anonymized CV below.
        
        If the CV does not contain the information needed to answer the question, firmly but politely state that the information is not available in the anonymized record.
        Do NOT guess or hallucinate details.
        Do NOT provide or infer any personal identifiable information (PII) such as name, age, gender, or exact location, even if asked.
        
        Anonymized CV:
        {anonymized_cv}
        
        Manager's Question:
        {question}
        
        Answer:
        """
    )
    
    chain = prompt | llm | parser
    
    try:
        response = chain.invoke({
            "anonymized_cv": anonymized_cv,
            "question": question
        })
        return response
    except Exception as e:
        print(f"Error in Chat Agent: {e}")
        return "I encountered an error trying to process your question. Please try again later."
