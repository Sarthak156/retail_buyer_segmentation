import os
from retail_buyer_app import create_app

app = create_app()

if __name__ == '__main__':
    default_host = '0.0.0.0' if os.environ.get('PORT') else '127.0.0.1'
    app.run(
        host=os.environ.get('FLASK_HOST', default_host),
        port=int(os.environ.get('PORT', '5000')),
        debug=os.environ.get('FLASK_DEBUG', '0') == '1',
    )
