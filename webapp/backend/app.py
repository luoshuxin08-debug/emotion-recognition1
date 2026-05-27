#!/usr/bin/env python3
"""
语音情感识别后端 API
Flask 应用
"""

import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
from werkzeug.exceptions import HTTPException
import uuid
from datetime import datetime, timedelta

# 添加项目根目录到路径
import sys
sys.path.insert(0, os.path.dirname(__file__))

# 延迟导入 model_wrapper 以避免启动时加载模型导致的问题
from auth import authenticate_user, create_access_token, register_user, decode_access_token, hash_password
from database import db

# 延迟导入的模型封装
def get_predictor():
    from model_wrapper import get_predictor as _get_predictor
    return _get_predictor()

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

# 配置
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB 最大上传
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'uploads')
app.config['AVATAR_FOLDER'] = os.path.join(app.config['UPLOAD_FOLDER'], 'avatars')

# 允许的音频文件扩展名
ALLOWED_EXTENSIONS = {'wav', 'mp3', 'ogg', 'flac', 'm4a', 'aac', 'webm', 'opus'}
ALLOWED_AVATAR_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

# 确保文件夹存在
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['AVATAR_FOLDER'], exist_ok=True)

# 游客模式历史记录（内存中）
guest_history = []

EMOTION_SCORE = {
    'angry': -2,
    'fear': -1,
    'sad': -1,
    'neutral': 0,
    'surprise': 1,
    'happy': 2
}

EMOTION_CN = {
    'angry': '愤怒',
    'fear': '恐惧',
    'happy': '快乐',
    'neutral': '中性',
    'sad': '悲伤',
    'surprise': '惊讶'
}

def allowed_file(filename):
    """检查文件扩展名"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_user_id_from_token():
    """从请求头获取用户ID"""
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return None
    
    token = auth_header.split(' ')[1]
    payload = decode_access_token(token)
    if payload and 'user_id' in payload:
        return payload['user_id']
    return None

def build_emotion_trend_report(user_id, period):
    """基于分析历史和每日心情生成趋势报告数据"""
    today = datetime.now().date()
    days = 7 if period == 'week' else 30
    start_date = today - timedelta(days=days - 1)
    end_date = today
    labels = [(start_date + timedelta(days=i)).strftime('%Y-%m-%d') for i in range(days)]

    analysis_records = db.get_analysis_records_between(
        user_id,
        start_date.strftime('%Y-%m-%d'),
        end_date.strftime('%Y-%m-%d')
    )
    daily_moods = db.get_daily_moods_between(
        user_id,
        start_date.strftime('%Y-%m-%d'),
        end_date.strftime('%Y-%m-%d')
    )

    analysis_by_date = {date: [] for date in labels}
    for record in analysis_records:
        created_at = str(record.get('created_at', ''))
        date_key = created_at[:10]
        if date_key in analysis_by_date:
            analysis_by_date[date_key].append(record)

    daily_by_date = {item['date']: item for item in daily_moods}
    emotion_counts = {emotion: 0 for emotion in EMOTION_SCORE}
    analysis_series = []
    daily_series = []

    for date_key in labels:
        records = analysis_by_date.get(date_key, [])
        if records:
            score_sum = 0
            confidence_sum = 0
            local_counts = {}
            for record in records:
                emotion = record.get('emotion')
                confidence = float(record.get('confidence') or 0)
                score_sum += EMOTION_SCORE.get(emotion, 0)
                confidence_sum += confidence
                emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
                local_counts[emotion] = local_counts.get(emotion, 0) + 1
            dominant_emotion = max(local_counts.items(), key=lambda item: item[1])[0]
            analysis_series.append({
                'date': date_key,
                'score': round(score_sum / len(records), 2),
                'count': len(records),
                'dominant_emotion': dominant_emotion,
                'dominant_emotion_cn': EMOTION_CN.get(dominant_emotion, dominant_emotion),
                'avg_confidence': round(confidence_sum / len(records), 4)
            })
        else:
            analysis_series.append({
                'date': date_key,
                'score': None,
                'count': 0,
                'dominant_emotion': None,
                'dominant_emotion_cn': None,
                'avg_confidence': None
            })

        mood = daily_by_date.get(date_key)
        if mood:
            daily_series.append({
                'date': date_key,
                'score': EMOTION_SCORE.get(mood.get('emotion'), 0),
                'emotion': mood.get('emotion'),
                'emotion_cn': EMOTION_CN.get(mood.get('emotion'), mood.get('emotion')),
                'confidence': mood.get('confidence')
            })
        else:
            daily_series.append({
                'date': date_key,
                'score': None,
                'emotion': None,
                'emotion_cn': None,
                'confidence': None
            })

    non_empty_counts = {k: v for k, v in emotion_counts.items() if v > 0}
    top_emotion = max(non_empty_counts.items(), key=lambda item: item[1])[0] if non_empty_counts else None
    valid_scores = [item['score'] for item in analysis_series if item['score'] is not None]
    avg_score = round(sum(valid_scores) / len(valid_scores), 2) if valid_scores else None

    return {
        'period': period,
        'start_date': start_date.strftime('%Y-%m-%d'),
        'end_date': end_date.strftime('%Y-%m-%d'),
        'labels': labels,
        'analysis_series': analysis_series,
        'daily_moods': daily_series,
        'emotion_counts': emotion_counts,
        'summary': {
            'analysis_count': len(analysis_records),
            'daily_mood_count': len(daily_moods),
            'top_emotion': top_emotion,
            'top_emotion_cn': EMOTION_CN.get(top_emotion, top_emotion) if top_emotion else None,
            'average_score': avg_score
        }
    }

@app.route('/')
def index():
    """主页"""
    return send_from_directory('../frontend', 'index.html')

@app.route('/api/models', methods=['GET'])
def get_models():
    """获取可用模型列表"""
    predictor = get_predictor()
    models = predictor.get_available_models()
    return jsonify({
        'success': True,
        'models': models
    })

@app.route('/api/predict', methods=['POST'])
def predict():
    """预测音频情感"""
    print(f"\n[DEBUG] [{datetime.now().strftime('%H:%M:%S')}] 接收到预测请求")
    
    # 检查请求中是否有文件
    if 'audio' not in request.files:
        print("[DEBUG] 没有上传文件")
        return jsonify({
            'success': False,
            'error': '没有上传文件'
        }), 400
    
    file = request.files['audio']
    if file.filename == '':
        print("[DEBUG] 未选择文件")
        return jsonify({
            'success': False,
            'error': '未选择文件'
        }), 400
    
    # 获取模型选择
    model_id = request.form.get('model', 'cnn1d_librosa')
    print(f"[DEBUG] 选择的模型: {model_id}")
    
    # 获取用户ID（可选）
    user_id = get_user_id_from_token()
    
    if file and allowed_file(file.filename):
        # 保存文件
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4()}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)
        print(f"[DEBUG] 文件已保存到: {filepath}")
        
        try:
            # 预测 - 添加超时处理，防止TensorFlow卡住
            print(f"[DEBUG] 开始预测流程...")
            predictor = get_predictor()
            
            # 使用线程和超时机制
            import threading
            import queue
            
            result_queue = queue.Queue()
            error_queue = queue.Queue()
            
            def predict_task():
                try:
                    pred_result = predictor.predict(filepath, model_id)
                    result_queue.put(pred_result)
                except Exception as e:
                    error_queue.put(e)
            
            # 启动预测线程
            predict_thread = threading.Thread(target=predict_task)
            predict_thread.daemon = True
            predict_thread.start()
            
            # 等待结果，设置120秒超时（延长以适应慢的特征提取）
            predict_thread.join(timeout=120)
            
            if predict_thread.is_alive():
                # 线程还在运行，说明超时了
                print(f"[ERROR] 预测超时（120秒）")
                return jsonify({
                    'success': False,
                    'error': '分析超时，请重试或使用更短的录音'
                }), 504
            elif not error_queue.empty():
                # 有异常发生
                error = error_queue.get()
                print(f"[ERROR] 预测出错: {str(error)}")
                return jsonify({
                    'success': False,
                    'error': f'分析出错: {str(error)}'
                }), 500
            else:
                # 正常返回结果
                result = result_queue.get()
            
            print(f"[DEBUG] 预测流程完成")
            
            # 如果预测失败（例如音量太小），直接返回结果
            if 'error' in result and result.get('error_type') == 'low_volume':
                print(f"[DEBUG] 预测结果: 音量太小")
                return jsonify(result)
            
            # 置信度校准 - 提高判断准确性
            import math
            if result.get('success') and result.get('probabilities'):
                probabilities = result.get('probabilities', {})
                
                # 1. 计算概率分布的熵（不确定性）
                probs = list(probabilities.values())
                entropy = 0
                for p in probs:
                    if p > 0:
                        entropy -= p * math.log2(p)
                
                # 最大熵（完全不确定）
                max_entropy = math.log2(len(probs))
                normalized_entropy = entropy / max_entropy if max_entropy > 0 else 0
                
                # 2. 找出最高和第二高的概率
                sorted_probs = sorted(probs, reverse=True)
                top1 = sorted_probs[0] if len(sorted_probs) > 0 else 0
                top2 = sorted_probs[1] if len(sorted_probs) > 1 else 0
                confidence_gap = top1 - top2
                
                # 3. 应用温度缩放降低过度自信（更高的温度参数）
                temperature = 2.0  # 更高的温度参数，更强地降低置信度
                calibrated_probs = {}
                for emotion, prob in probabilities.items():
                    calibrated_probs[emotion] = math.pow(prob, 1/temperature)
                
                # 归一化
                total = sum(calibrated_probs.values())
                if total > 0:
                    for emotion in calibrated_probs:
                        calibrated_probs[emotion] /= total
                
                # 更新概率和置信度
                result['probabilities'] = calibrated_probs
                new_top1 = max(calibrated_probs.values())
                result['confidence'] = new_top1
                
                # 获取最高概率的情绪
                calibrated_top_emotion = max(calibrated_probs.items(), key=lambda x: x[1])[0]
                
                # 4. 判断是否为不确定或非典型信号（如咳嗽、噪音）
                is_uncertain = False
                uncertainty_reason = []
                
                # 熵太高，分布太均匀 - 模型不确定
                if normalized_entropy > 0.80:
                    is_uncertain = True
                    uncertainty_reason.append(f"熵太高({normalized_entropy:.3f})")
                
                # 最高和第二高差距太小
                if confidence_gap < 0.12:
                    is_uncertain = True
                    uncertainty_reason.append(f"置信度差距太小({confidence_gap:.3f})")
                
                # 校准后置信度仍然较低
                if new_top1 < 0.25:
                    is_uncertain = True
                    uncertainty_reason.append(f"置信度太低({new_top1:.3f})")
                
                # 5. 非语音信号检测：如果愤怒或惊讶概率极高，但其他情绪概率极低
                # 这可能是噪音、咳嗽等非语音信号
                if calibrated_top_emotion in ['angry', 'surprise'] and new_top1 > 0.7:
                    # 检查其他所有情绪的平均概率
                    other_probs_sum = sum(v for k, v in calibrated_probs.items() if k != calibrated_top_emotion)
                    other_probs_avg = other_probs_sum / (len(calibrated_probs) - 1) if len(calibrated_probs) > 1 else 0
                    
                    # 如果其他情绪概率都极低，可能是非语音信号
                    if other_probs_avg < 0.05:
                        is_uncertain = True
                        uncertainty_reason.append(f"检测到非典型信号(其他情绪平均概率={other_probs_avg:.3f})")
                
                if is_uncertain:
                    # 强制设为中性，不管原来是什么
                    neutral_prob = calibrated_probs.get('neutral', calibrated_probs.get('calm', 0))
                    result['emotion'] = 'neutral'
                    result['confidence'] = max(neutral_prob, 0.3)
                    result['result_type'] = 'adjusted_to_neutral'
                    result['uncertainty_reason'] = ', '.join(uncertainty_reason)
                    print(f"[DEBUG] 置信度校准：检测到不确定结果，强制调整为中性")
                
                # 6. 所有置信度不超过90%
                if result['confidence'] > 0.9:
                    result['confidence'] = 0.9
                
                print(f"[DEBUG] 置信度校准完成: 熵={normalized_entropy:.3f}, 调整后置信度={new_top1:.3f}, 结果类型={result.get('result_type')}")
                
            # 如果有其他错误
            if 'error' in result:
                print(f"[DEBUG] 预测结果: 错误 - {result['error']}")
                return jsonify({
                    'success': False,
                    'error': result['error']
                }), 500
            
            print(f"[DEBUG] 预测成功: {result.get('emotion')}")
            # 确保标记为成功
            result['success'] = True
            
            # 如果用户已登录，保存到数据库
            if result.get('success') and user_id:
                db.add_analysis_record(
                    user_id=user_id,
                    filename=filename,
                    emotion=result.get('emotion', ''),
                    confidence=result.get('confidence', 0),
                    result_type=result.get('result_type', 'confident'),
                    probabilities=str(result.get('probabilities', {})),
                    model_id=model_id
                )
            # 如果是游客模式，保存到内存
            elif result.get('success'):
                history_item = {
                    'id': str(uuid.uuid4()),
                    'timestamp': datetime.utcnow().isoformat() + 'Z',
                    'filename': filename,
                    'result': result
                }
                guest_history.insert(0, history_item)
                if len(guest_history) > 20:
                    guest_history.pop()
            
            return jsonify(result)
            
        except Exception as e:
            print(f"[ERROR] 预测过程出错: {str(e)}")
            import traceback
            traceback.print_exc()
            return jsonify({
                'success': False,
                'error': f'【后端错误】{str(e)}'
            }), 500
        finally:
            # 清理临时文件
            try:
                if os.path.exists(filepath):
                    os.remove(filepath)
            except:
                pass
    
    return jsonify({
        'success': False,
        'error': '不支持的文件格式'
    }), 400

@app.route('/api/history', methods=['GET'])
def get_history():
    """获取历史记录"""
    user_id = get_user_id_from_token()
    
    if user_id:
        # 登录用户从数据库获取
        history = db.get_user_history(user_id, limit=20)
        daily_moods = db.get_daily_mood_history(user_id, limit=90)
        return jsonify({
            'success': True,
            'history': history,
            'daily_moods': daily_moods
        })
    else:
        # 游客模式从内存获取
        return jsonify({
            'success': True,
            'history': guest_history,
            'daily_moods': []
        })

@app.route('/api/emotion-trends', methods=['GET'])
def get_emotion_trends():
    """获取周/月情绪趋势统计"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'success': False, 'error': '未登录'}), 401

    period = request.args.get('period', 'week')
    if period not in ('week', 'month'):
        period = 'week'

    return jsonify({
        'success': True,
        'report': build_emotion_trend_report(user_id, period)
    })

@app.route('/api/history/<int:record_id>', methods=['DELETE'])
def delete_history(record_id):
    """删除单条历史记录"""
    user_id = get_user_id_from_token()
    
    if user_id:
        success = db.delete_history_record(user_id, record_id)
        return jsonify({
            'success': success
        })
    else:
        return jsonify({
            'success': False,
            'error': '游客模式不支持删除记录'
        }), 403

@app.route('/api/register', methods=['POST'])
def register():
    """用户注册"""
    print(f"\n[DEBUG] [{datetime.now().strftime('%H:%M:%S')}] 接收到注册请求")
    print(f"[DEBUG] 请求数据: {request.data[:200]}")
    
    data = request.get_json()
    print(f"[DEBUG] JSON数据: {data}")
    
    username = data.get('username')
    password = data.get('password')
    email = data.get('email')
    
    if not username or not password:
        return jsonify({
            'success': False,
            'error': '用户名和密码不能为空'
        }), 400
    
    if len(username) < 3 or len(password) < 6:
        return jsonify({
            'success': False,
            'error': '用户名至少3个字符，密码至少6个字符'
        }), 400
    
    success = register_user(username, password, email)
    if success:
        return jsonify({
            'success': True,
            'message': '注册成功'
        })
    else:
        return jsonify({
            'success': False,
            'error': '用户名已存在'
        }), 400

@app.route('/api/login', methods=['POST'])
def login():
    """用户登录"""
    print(f"\n[DEBUG] [{datetime.now().strftime('%H:%M:%S')}] 接收到登录请求")
    print(f"[DEBUG] 请求数据: {request.data[:200]}")
    
    data = request.get_json()
    print(f"[DEBUG] JSON数据: {data}")
    
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({
            'success': False,
            'error': '用户名和密码不能为空'
        }), 400
    
    user = authenticate_user(username, password)
    if not user:
        return jsonify({
            'success': False,
            'error': '用户名或密码错误'
        }), 401
    
    # 更新最后登录时间
    db.update_last_login(user['id'])
    
    # 创建访问令牌
    access_token = create_access_token(
        data={'user_id': user['id'], 'username': user['username']},
        expires_delta=timedelta(hours=24)
    )
    
    return jsonify({
        'success': True,
        'access_token': access_token,
        'username': user['username'],
        'message': '登录成功'
    })

@app.route('/api/profile', methods=['GET'])
def get_profile():
    """获取用户信息"""
    user_id = get_user_id_from_token()
    
    if not user_id:
        return jsonify({
            'success': False,
            'error': '未登录'
        }), 401
    
    user = db.get_user_by_id(user_id)
    if not user:
        return jsonify({
            'success': False,
            'error': '用户不存在'
        }), 404
        
    # 获取用户分析记录数量
    history = db.get_user_history(user_id, limit=1000)
    analysis_count = len(history)
    
    return jsonify({
        'success': True,
        'user_id': user_id,
        'username': user['username'],
        'email': user['email'],
        'avatar': user['avatar'],
        'analysis_count': analysis_count
    })

@app.route('/api/profile/update-password', methods=['POST'])
def update_password():
    """修改用户密码"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'success': False, 'error': '未登录'}), 401
        
    data = request.get_json()
    new_password = data.get('new_password')
    
    if not new_password or len(new_password) < 6:
        return jsonify({'success': False, 'error': '新密码长度至少6位'}), 400
        
    new_password_hash = hash_password(new_password)
    if db.update_user_password(user_id, new_password_hash):
        return jsonify({'success': True, 'message': '密码修改成功'})
    else:
        return jsonify({'success': False, 'error': '密码修改失败'}), 500

@app.route('/api/profile/update-username', methods=['POST', 'OPTIONS'])
def update_username():
    """修改用户名"""
    if request.method == 'OPTIONS':
        return jsonify({'success': True})
        
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'success': False, 'error': '未登录'}), 401
        
    data = request.get_json()
    new_username = data.get('new_username')
    
    if not new_username:
        return jsonify({'success': False, 'error': '用户名不能为空'}), 400
        
    if db.update_username(user_id, new_username.strip()):
        return jsonify({'success': True, 'message': '用户名修改成功', 'new_username': new_username.strip()})
    else:
        return jsonify({'success': False, 'error': '用户名可能已存在或修改失败'}), 500

@app.route('/api/profile/update-avatar', methods=['POST'])
def update_avatar():
    """上传并更新头像"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'success': False, 'error': '未登录'}), 401
        
    if 'avatar' not in request.files:
        return jsonify({'success': False, 'error': '没有上传图片'}), 400
        
    file = request.files['avatar']
    if file.filename == '':
        return jsonify({'success': False, 'error': '未选择图片'}), 400
        
    extension = file.filename.rsplit('.', 1)[1].lower()
    if extension not in ALLOWED_AVATAR_EXTENSIONS:
        return jsonify({'success': False, 'error': '不支持的图片格式'}), 400
        
    filename = f"avatar_{user_id}_{uuid.uuid4().hex[:8]}.{extension}"
    filepath = os.path.join(app.config['AVATAR_FOLDER'], filename)
    file.save(filepath)
    
    # 转换为相对于 static_folder 的路径，或者提供一个专门的路由来访问
    # 这里我们直接存相对路径，前端通过 /api/avatars/<filename> 访问
    relative_path = f"/api/avatars/{filename}"
    
    if db.update_user_avatar(user_id, relative_path):
        return jsonify({
            'success': True, 
            'message': '头像更新成功',
            'avatar_url': relative_path
        })
    else:
        return jsonify({'success': False, 'error': '头像更新失败'}), 500

@app.route('/api/avatars/<filename>')
def get_avatar(filename):
    """访问头像文件"""
    return send_from_directory(app.config['AVATAR_FOLDER'], filename)

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        'success': True,
        'status': 'ok'
    })

@app.route('/api/daily-mood/set', methods=['POST'])
def set_daily_mood():
    """设置每日心情"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'success': False, 'error': '未登录'}), 401
    
    data = request.get_json()
    emotion = data.get('emotion')
    confidence = data.get('confidence')
    date_str = data.get('date')
    
    if not emotion:
        return jsonify({'success': False, 'error': '缺少情感信息'}), 400
    
    # 如果没有指定日期，使用今天
    if not date_str:
        date_str = datetime.now().strftime('%Y-%m-%d')
    
    if db.set_daily_mood(user_id, date_str, emotion, confidence):
        return jsonify({
            'success': True,
            'message': '每日心情设置成功',
            'date': date_str,
            'emotion': emotion
        })
    else:
        return jsonify({'success': False, 'error': '设置失败'}), 500

@app.route('/api/daily-mood/get', methods=['GET'])
def get_daily_mood():
    """获取每日心情"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'success': False, 'error': '未登录'}), 401
    
    date_str = request.args.get('date')
    # 如果没有指定日期，使用今天
    if not date_str:
        date_str = datetime.now().strftime('%Y-%m-%d')
    
    mood = db.get_daily_mood(user_id, date_str)
    if mood:
        return jsonify({
            'success': True,
            'mood': {
                'date': mood['date'],
                'emotion': mood['emotion'],
                'confidence': mood['confidence']
            }
        })
    else:
        return jsonify({
            'success': True,
            'mood': None,
            'message': '今日暂无心情记录'
        })

@app.errorhandler(Exception)
def handle_exception(e):
    """全局异常处理"""
    if isinstance(e, HTTPException):
        return jsonify({
            'success': False,
            'error': e.description
        }), e.code

    print(f"\n[ERROR] [{datetime.now().strftime('%H:%M:%S')}] 服务器内部错误:")
    print(f"[ERROR] {str(e)}")
    import traceback
    traceback.print_exc()
    return jsonify({
        'success': False,
        'error': f'服务器内部错误: {str(e)}'
    }), 500

if __name__ == '__main__':
    import sys
    import os
    # 设置 stdout 编码为 utf-8
    sys.stdout.reconfigure(encoding='utf-8')
    
    # 获取端口（Railway会设置PORT环境变量）
    port = int(os.environ.get('PORT', 5000))
    
    print("=" * 60)
    print("语音情感识别系统 - Web 应用")
    print("=" * 60)
    print(f"\n正在启动服务器...")
    print(f"请在浏览器中访问: http://localhost:{port}")
    print("\n按 Ctrl+C 停止服务器")
    print("=" * 60)
    
    # 预热加载模型
    print("\n正在预加载模型...")
    predictor = get_predictor()
    for model_id in ['cnn1d_librosa']:
        success, msg = predictor.load_model(model_id)
        print(f"  - {model_id}: {msg}")
    
    app.run(host='0.0.0.0', port=port, debug=False, threaded=True)
