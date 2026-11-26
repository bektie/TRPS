import uvicorn
uvicorn.run('gatelog.app:create_app',factory=True,host='0.0.0.0',port=8080)
