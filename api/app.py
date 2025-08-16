import os
import Orange
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
import pandas as pd
import numpy as np  

# --- راه‌اندازی اولیه ---
app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = 'uploads'
# ساخت پوشه آپلود اگر وجود نداشته باشد
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# --- دیکشنری برای نگهداری مدل‌های آموزش دیده ---
# ساختار:
# {
#   "filename.csv": {
#     "model": <Orange Model Object>,
#     "slope": 1.23,
#     "intercept": 4.56,
#     "input_column": "X",
#     "output_column": "Y"
#   }
# }
models = {}


# --- اندپوینت ۱: آپلود فایل CSV ---
@app.route('/upload', methods=['POST'])
def upload_file():
    """
    این اندپوینت یک فایل CSV را دریافت کرده و در پوشه 'uploads' ذخیره می‌کند.
    """
    if 'file' not in request.files:
        return jsonify({"error": "No file part in the request"}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    if file and file.filename.endswith('.csv'):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        return jsonify({
            "message": "File uploaded successfully",
            "filename": filename
        }), 201
    else:
        return jsonify({"error": "Invalid file type, please upload a CSV file"}), 400


# --- اندپوینت ۲: آموزش مدل رگرسیون خطی ---
@app.route('/train', methods=['POST'])
def train_model():
    """
    نام فایل، ستون ورودی (X) و ستون خروجی (Y) را گرفته و مدل را آموزش می‌دهد.
    شیب و عرض از مبدا را در دیکشنری models ذخیره می‌کند.
    """
    data = request.get_json()
    filename = data.get('filename')
    input_col = data.get('input_column')
    output_col = data.get('output_column')

    if not all([filename, input_col, output_col]):
        return jsonify({"error": "Missing 'filename', 'input_column', or 'output_column'"}), 400

    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if not os.path.exists(filepath):
        return jsonify({"error": f"File '{filename}' not found"}), 404

    # بارگذاری داده‌ها با Orange
    try:
        table = Orange.data.Table(filepath)
        
        # تعیین متغیرهای ورودی و خروجی
        domain = Orange.data.Domain(
            [table.domain[input_col]],  # متغیر ورودی (X)
            table.domain[output_col]    # متغیر خروجی (Y)
        )
        
        # ساخت یک جدول جدید با دامین مشخص شده
        data_with_domain = Orange.data.Table.from_table(domain, table)

        # ایجاد و آموزش مدل رگرسیون خطی
        learner = Orange.regression.LinearRegressionLearner()
        model = learner(data_with_domain)

        # استخراج شیب و عرض از مبدا
        # چون رگرسیون ساده است، یک شیب (ضریب) داریم
        slope = model.coefficients[0]
        intercept = model.intercept

        # ذخیره اطلاعات مدل
        models[filename] = {
            "model": model,
            "slope": slope,
            "intercept": intercept,
            "input_column": input_col,
            "output_column": output_col
        }

        return jsonify({
            "message": f"Model for '{filename}' trained successfully.",
            "slope": slope,
            "intercept": intercept
        })
    except Exception as e:
        return jsonify({"error": f"An error occurred during training: {str(e)}"}), 500


# --- اندپوینت ۳: دریافت پارامترهای مدل ---
@app.route('/model/<string:filename>', methods=['GET'])
def get_model_params(filename):
    """
    با گرفتن نام فایل (پروژه)، شیب و عرض از مبدا را برمی‌گرداند.
    """
    model_data = models.get(filename)
    if not model_data:
        return jsonify({"error": "Model not found for this file"}), 404

    return jsonify({
        "filename": filename,
        "slope": model_data['slope'],
        "intercept": model_data['intercept']
    })


# --- اندپوینت ۴: ارزیابی مدل ---
# این تابع را در فایل app.py به طور کامل جایگزین کنید

@app.route('/evaluate/<string:filename>', methods=['GET'])
def evaluate_model(filename):
    """
    مدل را بر اساس داده‌های اصلی ارزیابی کرده و معیارهای مرسوم را برمی‌گرداند. (نسخه صحیح)
    """
    model_data = models.get(filename)
    if not model_data:
        return jsonify({"error": "Model not found. Please train the model first."}), 404

    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if not os.path.exists(filepath):
        return jsonify({"error": f"Data file '{filename}' not found for evaluation"}), 404

    try:
        table = Orange.data.Table(filepath)
        domain = Orange.data.Domain(
            [table.domain[model_data['input_column']]],
            table.domain[model_data['output_column']]
        )
        data_with_domain = Orange.data.Table.from_table(domain, table)

        # --- بخش اصلاح شده ---
        # ۱. یک یادگیرنده جدید (learner) ایجاد می‌کنیم
        learner = Orange.regression.LinearRegressionLearner()

        # ۲. از متد استاندارد CrossValidation برای ارزیابی استفاده می‌کنیم
        # این متد به جای مدل آموزش‌دیده، خود یادگیرنده را به عنوان ورودی می‌گیرد
        # k=5 یعنی داده‌ها به ۵ بخش تقسیم شده و ارزیابی ۵ بار انجام می‌شود
        results = Orange.evaluation.CrossValidation(data_with_domain, [learner], k=5)
        # --- پایان بخش اصلاح شده ---

        # بقیه کد برای استخراج نتایج صحیح است و بدون تغییر باقی می‌ماند
        r2 = Orange.evaluation.R2(results)[0]
        mse = Orange.evaluation.MSE(results)[0]
        rmse = Orange.evaluation.RMSE(results)[0]
        mae = Orange.evaluation.MAE(results)[0]

        return jsonify({
            "filename": filename,
            "evaluation_metrics": {
                "R2_score": r2,
                "Mean_Squared_Error_MSE": mse,
                "Root_Mean_Squared_Error_RMSE": rmse,
                "Mean_Absolute_Error_MAE": mae
            }
        })
    except Exception as e:
        print(f"--- ERROR IN /evaluate ENDPOINT FOR FILE: {filename} ---")
        traceback.print_exc()
        print("--- END OF ERROR TRACEBACK ---")
        return jsonify({"error": f"An internal error occurred during evaluation: {str(e)}"}), 500
        
@app.route('/data/<string:filename>', methods=['GET'])
def get_data(filename):
    """
    محتوای یک فایل CSV را خوانده و ستون‌های عددی و داده‌های آن را
    به صورت JSON برمی‌گرداند. (نسخه مقاوم شده)
    """
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if not os.path.exists(filepath):
        return jsonify({"error": "File not found on server"}), 404
    
    # بلوک try...except برای مدیریت خطاهای احتمالی هنگام خواندن فایل
    try:
        # تلاش برای خواندن فایل CSV
        df = pd.read_csv(filepath)
        
        # فقط ستون‌های عددی را برای رسم نمودار انتخاب می‌کنیم
        numeric_df = df.select_dtypes(include=np.number)

        # اگر هیچ ستون عددی پیدا نشد، یک پیام مناسب برگردان
        if numeric_df.empty:
            return jsonify({
                "error": "No numeric columns found in the provided CSV file."
            }), 400

        data_dict = numeric_df.to_dict(orient='list')

        return jsonify({
            "columns": numeric_df.columns.tolist(),
            "data": data_dict
        })
    except Exception as e:
        # در صورت بروز هرگونه خطا، آن را به صورت JSON برگردان
        # این کار از کرش کردن سرور جلوگیری می‌کند
        print(f"Error processing file {filename}: {e}") # چاپ خطا در کنسول سرور برای دیباگ
        return jsonify({"error": f"Failed to process CSV file: {str(e)}"}), 500


# --- اجرای برنامه ---
if __name__ == '__main__':
    # در محیط واقعی باید از یک وب سرور مانند Gunicorn استفاده شود
    app.run(debug=True, port=5000)