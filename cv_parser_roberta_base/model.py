from fastapi.responses import JSONResponse
import json

def convert_JSON(result):
    """
    Convert the parsed CV result to a JSON format.        
    Returns:
        JSONResponse: A JSON response containing the parsed CV data.
    """
    # Save the result to a file (optional)
    with open("parsed_cv_output.json", "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
    return JSONResponse(content=result)