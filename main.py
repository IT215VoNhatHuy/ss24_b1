from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse


app = FastAPI(
    title="MegaMart ERP API",
    description="RBAC Middleware + CORS Security",
    version="1.0.0"
)

ALLOWED_ORIGINS = [
    "https://internal.megamart.com"
]

app.add_middleware(
    CORSMiddleware,

    # Chỉ cho phép Frontend chính thức
    allow_origins=ALLOWED_ORIGINS,

    # Cho phép credentials nếu cần
    allow_credentials=True,

    # Chỉ GET và POST theo yêu cầu
    allow_methods=[
        "GET",
        "POST"
    ],

    # Chỉ cho phép 2 header
    allow_headers=[
        "Content-Type",
        "X-User-Role"
    ]
)


ROLES = {
    "ADMIN",
    "HR",
    "STAFF"
}

ROLE_PERMISSIONS = {

    # Quản lý bảng lương
    "/api/v1/salary/modify": {
        "ADMIN",
        "HR"
    },

    # Cài đặt hệ thống
    "/api/v1/system/settings": {
        "ADMIN"
    },

    # Thông tin cá nhân
    "/api/v1/profile": {
        "ADMIN",
        "HR",
        "STAFF"
    }
}


@app.middleware("http")
async def rbac_middleware(
    request: Request,
    call_next
):

    path = request.url.path


    if request.method == "OPTIONS":

        response = await call_next(request)

        response.headers[
            "X-System-Name"
        ] = "MegaMart ERP"

        return response


    public_paths = {
        "/",
        "/health",
        "/docs",
        "/openapi.json",
        "/redoc"
    }


    if path in public_paths:

        response = await call_next(request)

        response.headers[
            "X-System-Name"
        ] = "MegaMart ERP"

        return response


    if path not in ROLE_PERMISSIONS:

        response = await call_next(request)

        response.headers[
            "X-System-Name"
        ] = "MegaMart ERP"

        return response


    user_role = request.headers.get("X-User-Role")

    if not user_role:

        return JSONResponse(
            status_code=403,
            content={
                "error": "Permission Denied"
            },
            headers={
                "X-System-Name": "MegaMart ERP"
            }
        )

    user_role = user_role.upper()

    if user_role not in ROLES:

        return JSONResponse(
            status_code=403,
            content={
                "error": "Permission Denied"
            },
            headers={
                "X-System-Name": "MegaMart ERP"
            }
        )

    allowed_roles = ROLE_PERMISSIONS[path]

    if user_role not in allowed_roles:

        return JSONResponse(
            status_code=403,
            content={
                "error": "Permission Denied"
            },
            headers={
                "X-System-Name": "MegaMart ERP"
            }
        )


    response = await call_next(request)

    response.headers[
        "X-System-Name"
    ] = "MegaMart ERP"


    return response

@app.get("/")
def root():

    return {
        "message": "MegaMart ERP API is running"
    }

@app.get("/health")
def health_check():

    return {
        "status": "UP",
        "system": "MegaMart ERP"
    }


@app.get("/api/v1/salary/modify")
def modify_salary():

    return {
        "message": "Salary modification API",
        "status": "success"
    }


@app.get("/api/v1/system/settings")
def system_settings():

    return {
        "message": "System settings",
        "status": "success"
    }

@app.get("/api/v1/profile")
def profile():

    return {
        "message": "Personal profile",
        "status": "success"
    }