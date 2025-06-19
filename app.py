from flask import *
import pymysql
import sms
import mpesa


# Initialize Flask app
app = Flask(__name__)


connection=pymysql.connect(host='localhost',user='root',password='',database='mugeni') #creating a connection to our database using function connect
cursor=connection.cursor()
app.secret_key="bazenga" #We are cerating secret keys to secure our sessions/make it unique

# Home Route
@app.route('/')
def home():
    connection=pymysql.connect(host='localhost',user='root',password='', database='mugeni') #creating a connection to our database using function connect
    sql='SELECT * FROM products WHERE product_category="Bags"'
    sql1='SELECT * FROM products WHERE product_category="Hats"'
    sql2='SELECT * FROM products WHERE product_category="Cloths"'
    sql3='SELECT * FROM products WHERE product_category="Shoes"'
    sql4='SELECT * FROM products WHERE product_category="Others"'


    cursor=connection.cursor()
    cursor1=connection.cursor()
    cursor2=connection.cursor()
    cursor3=connection.cursor()
    cursor4=connection.cursor()

    cursor.execute(sql)
    cursor1.execute(sql1)
    cursor2.execute(sql2)
    cursor3.execute(sql3)
    cursor4.execute(sql4)
     
    data=cursor.fetchall() #fetchall is used to fetch all remaining rows from the result set of a query. fetchmany(size=20) si used to fetch a specified number of goods from the result set, ie 20 rows, fetchone is used to fetch a single row from the result of a query
    data1=cursor1.fetchall()
    data2=cursor2.fetchall()
    data3=cursor3.fetchall()
    data4=cursor4.fetchall()
    
    return render_template('index.html',category_Bags=data,category_Hats=data1,category_Cloths=data2,category_Shoes=data3,category_Others=data4)
    
# Upload Product Route
@app.route('/upload', methods=['POST', 'GET'])
def upload():
    if request.method == 'POST':
        product_id=request.form['product_id']
        product_name = request.form['product_name']
        product_desc = request.form['product_desc']
        product_cost = request.form['product_cost']
        product_category = request.form['product_category']
        product_image = request.files['product_image_name']

        # Save image file
        image_filename = product_image.filename
        product_image.save(f'static/images/{image_filename}')

        # connecting to the database
        connection=pymysql.connect(host='localhost',user='root',password='', database='mugeni') 
        cursor = connection.cursor()

        sql = "INSERT INTO products (product_id,product_name, product_desc, product_cost, product_category, product_image_name) VALUES (%s,%s, %s, %s, %s, %s)"
        cursor.execute(sql, (product_id,product_name, product_desc, product_cost, product_category, image_filename))

        connection.commit()
        cursor.close()
        connection.close()

        return render_template('upload.html', message='Product added successfully')
    
    return render_template('upload.html')

# Single Product Route
@app.route('/single_item/<product_id>')
def single_item(product_id):
    sql='SELECT * FROM products WHERE product_id=%s'
    cursor.execute(sql,product_id)
    product=cursor.fetchone()
    return render_template('single_item.html',product=product)

# Signup Route
@app.route('/signup', methods=['POST', 'GET'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        phone = request.form['Phone']
        password1 = request.form['password1']
        password2 = request.form['password2']

        # Password validation
        if len(password1) < 8:
            return render_template('signup.html', error='Password must be at least 8 characters')
        if password1 != password2:
            return render_template('signup.html', error2='Passwords must match')

        
        cursor = connection.cursor()

        sql = "INSERT INTO users (username, password, email, phone) VALUES (%s, %s, %s, %s)"
        cursor.execute(sql, (username, password1, email, phone))

        connection.commit()
        cursor.close()
        connection.close()

        sms.send_sms(phone, "Thank you for registering")  # Send confirmation SMS
        return render_template('signup.html', success='Signed up successfully')
    
    return render_template('signup.html')

# Login Route
@app.route('/login', methods=['POST', 'GET'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password1']

        
        cursor = connection.cursor()

        sql = "SELECT * FROM users WHERE username=%s AND password=%s"
        cursor.execute(sql, (username, password))
        user = cursor.fetchone()

        cursor.close()
        connection.close()

        if not user:
            return render_template('login.html', error='Invalid credentials')

        session['key'] = username  # Start session
        return redirect('/')
    
    return render_template('login.html')

# Logout Route
@app.route('/logout')
def logout():
    session.clear()  # End session
    return redirect('/login')

# Mpesa Payment Route
@app.route('/mpesa', methods=['POST'])
def mpesa_payment():
    phone = request.form['phone']
    amount = request.form['amount']

    mpesa.stk_push(phone, amount)  # Trigger STK push
    return '<h3>Please complete the payment on your phone.</h3><a href="/" class="btn btn-dark btn-sm">Back Home</a>'

# Merchant Registration Route
@app.route('/merchant', methods=['POST', 'GET'])
def merchant():
    if request.method == 'POST':
        firstname = request.form['firstname']
        secondname = request.form['secondname']
        lastname = request.form['lastname']
        national_ID = request.form['national_ID']
        county = request.form['county']

        
        cursor = connection.cursor()

        sql = "INSERT INTO merchant (firstname, secondname, lastname, national_ID, county) VALUES (%s, %s, %s, %s, %s)"
        cursor.execute(sql, (firstname, secondname, lastname, national_ID, county))

        connection.commit()
        cursor.close()
        connection.close()

        return render_template('merchant.html', message='Added successfully')

    return render_template('merchant.html')

# Footer Route
@app.route('/footer')
def footer():
    return render_template('footer.html')

# Run Flask App
if __name__ == '__main__':
    app.run(debug=True, port=5050)
