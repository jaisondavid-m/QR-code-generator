from fastapi import FastAPI,HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel,HttpUrl
import qrcode
from io import BytesIO
import uvicorn

app = FastAPI(title="QR Code Generator API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class URLRequest(BaseModel):
    url:HttpUrl

@app.get("/")
async def root():
    return {
        "message":"Welcome to QR Generator Backend"
    }

@app.post("/generate-qr")
async def generate_qr(request: URLRequest):
    try:
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )

        qr.add_data(str(request.url))
        qr.make(fit=True)

        img = qr.make_image(fill_color="black",back_color="white")

        img_byte_arr=BytesIO()
        img.save(img_byte_arr,format='PNG')
        img_byte_arr.seek(0)

        return StreamingResponse(
            img_byte_arr,
            media_type="image/png",
            headers={
                "Content-Disposition":f"inline; filename=qrcode.png"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500,detail=f"Error While Generating QR Code")
    
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)