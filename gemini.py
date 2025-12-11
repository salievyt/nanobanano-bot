import google.generativeai as genai
from dotenv import load_dotenv
import os
from PIL import Image
import base64
import io

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model_name = os.getenv("MODEL_NAME", "gemini-2.5-flash-image")

model = genai.GenerativeModel(model_name)

def generate_image(prompt: str):
    try:
        response = model.generate_content(
            [
                "Generate an image based on this description: " + prompt
            ]
        )
        
        if response.parts:
            for part in response.parts:
                if hasattr(part, 'inline_data') and part.inline_data and hasattr(part.inline_data, 'data'):
                    img_bytes = part.inline_data.data
                    if img_bytes:  
                        return Image.open(io.BytesIO(img_bytes))
        
        print(f"No image data found in response. Response parts: {response.parts}")
        return None
    except Exception as e:
        print(f"Error generating image: {e}")
        import traceback
        traceback.print_exc()
        return None

def edit_image(image_path: str, prompt: str):
    """Edit an existing image based on a text description"""
    try:
        # Open and prepare the image
        img = Image.open(image_path)
        
        # Convert to RGB if necessary
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Save to bytes
        img_byte_arr = io.BytesIO()
        img.save(img_byte_arr, format='PNG')
        img_bytes = img_byte_arr.getvalue()
        
        # Create message with image and edit prompt
        response = model.generate_content(
            [
                "Edit this image according to the following description: " + prompt,
                {
                    "mime_type": "image/png",
                    "data": img_bytes
                }
            ]
        )
        
        # Extract the edited image from response
        if response.parts:
            for part in response.parts:
                if hasattr(part, 'inline_data') and part.inline_data and hasattr(part.inline_data, 'data'):
                    edited_img_bytes = part.inline_data.data
                    if edited_img_bytes:
                        return Image.open(io.BytesIO(edited_img_bytes))
        
        print(f"No edited image found in response. Response parts: {response.parts}")
        return None
    except Exception as e:
        print(f"Error editing image: {e}")
        import traceback
        traceback.print_exc()
        return None