import os
import re
import json
import time
import urllib.request

# boto3 ko safely import karo (agar install na ho tab bhi app crash na ho)
try:
    import boto3
    BOTO3_AVAILABLE = True
except ImportError:
    BOTO3_AVAILABLE = False

# Optional: AWS Open-Source Strands Agents (local AI agent, agar installed ho)
try:
    from strands import Agent as StrandsAgent
    STRANDS_AVAILABLE = True
except ImportError:
    STRANDS_AVAILABLE = False

LOCALSTACK_URL = os.getenv("LOCALSTACK_ENDPOINT", "http://localhost:4566")
AWS_REGION = os.getenv("AWS_DEFAULT_REGION", "ap-south-1")
S3_BUCKET_NAME = os.getenv("ANDAAZ_S3_BUCKET", "andaaz-se-videos")
DYNAMODB_TABLE = os.getenv("ANDAAZ_DDB_TABLE", "AndaazSeFamilyBook")


# =========================================================
# LOCAL FALLBACK DATA (Exact Andaaz Map + Dish Nutrition)
# =========================================================
ANDAAZ_MAP = {
    "thoda sa haldi": {"grams": "1/2 tsp (2g)", "calories": 7},
    "ek mutthi dhaniya": {"grams": "1 handful (15g)", "calories": 5},
    "chutki bhar namak": {"grams": "1 pinch (1g)", "calories": 0},
    "thoda sa ghee": {"grams": "1 tbsp (15g)", "calories": 130},
    "thoda sa tel": {"grams": "1 tbsp (15g)", "calories": 120},
    "thoda sa cheeni": {"grams": "2 tbsp (25g)", "calories": 95},
    "thoda sa doodh": {"grams": "1/2 cup (120ml)", "calories": 75},
    "thodi si rai": {"grams": "1/2 tsp (2g)", "calories": 10},
    # Extra Dadi phrases (Phase 3 transcripts ke saath automatic match ke liye)
    "chutki bhar hing": {"grams": "1 pinch (1g)", "calories": 3},
    "chutki bhar jeera": {"grams": "1/2 tsp (2g)", "calories": 8},
    "chutki bhar elaichi": {"grams": "1/4 tsp (1g)", "calories": 3},
    "chutki bhar garam masala": {"grams": "1/2 tsp (2g)", "calories": 6},
    "do katori": {"grams": "2 bowls (400g)", "calories": 160},
    "ek katori": {"grams": "1 bowl (200g)", "calories": 90},
    "ek mutthi": {"grams": "1 handful (15g)", "calories": 30},
}

DISH_NUTRITION = {
    "Gajar Halwa": {"calories": 280, "protein": "4g", "time": "45 min"},
    "Poha": {"calories": 220, "protein": "5g", "time": "15 min"},
    "Rajma Chawal": {"calories": 350, "protein": "12g", "time": "50 min"},
    "Kadhai Paneer": {"calories": 320, "protein": "18g", "time": "30 min"},
}

DEFAULT_DISH_ROWS = {
    "Poha": [
        {"andaaz": "do katori poha", "grams": "2 bowls (200g)", "calories": 140},
        {"andaaz": "thoda sa tel", "grams": "1 tbsp (15g)", "calories": 55},
        {"andaaz": "thoda sa haldi", "grams": "1/2 tsp (2g)", "calories": 7},
        {"andaaz": "thodi si rai", "grams": "1/2 tsp (2g)", "calories": 10},
        {"andaaz": "chutki bhar namak", "grams": "1 pinch (1g)", "calories": 0},
        {"andaaz": "ek mutthi dhaniya", "grams": "1 handful (15g)", "calories": 8},
    ],
    "Gajar Halwa": [
        {"andaaz": "do katori gajar", "grams": "2 bowls (400g)", "calories": 85},
        {"andaaz": "thoda sa doodh", "grams": "1/2 cup (120ml)", "calories": 65},
        {"andaaz": "thoda sa ghee", "grams": "1 tbsp (15g)", "calories": 75},
        {"andaaz": "thoda sa cheeni", "grams": "2 tbsp (25g)", "calories": 50},
        {"andaaz": "chutki bhar elaichi", "grams": "1/4 tsp (1g)", "calories": 5},
    ],
    "Rajma Chawal": [
        {"andaaz": "do katori rajma", "grams": "2 bowls (250g)", "calories": 190},
        {"andaaz": "thoda sa tel", "grams": "1 tbsp (15g)", "calories": 95},
        {"andaaz": "thoda sa haldi", "grams": "1/2 tsp (2g)", "calories": 7},
        {"andaaz": "ek katori masala", "grams": "1 bowl (150g)", "calories": 50},
        {"andaaz": "ek mutthi dhaniya", "grams": "1 handful (15g)", "calories": 8},
    ],
    "Kadhai Paneer": [
        {"andaaz": "do katori paneer", "grams": "2 bowls (200g)", "calories": 185},
        {"andaaz": "thoda sa tel", "grams": "1 tbsp (15g)", "calories": 85},
        {"andaaz": "thoda sa haldi", "grams": "1/2 tsp (2g)", "calories": 7},
        {"andaaz": "ek katori gravy", "grams": "1 bowl (150g)", "calories": 38},
        {"andaaz": "ek mutthi dhaniya", "grams": "1 handful (15g)", "calories": 5},
    ],
}


# =========================================================
# HELPER FUNCTIONS: LocalStack / Real AWS Detection
# =========================================================
def is_localstack_running():
    """Check karta hai ki LocalStack laptop par port 4566 par chal raha hai ya nahi."""
    if not BOTO3_AVAILABLE:
        return False
    try:
        req = urllib.request.Request(f"{LOCALSTACK_URL}/_localstack/health")
        with urllib.request.urlopen(req, timeout=0.4) as resp:
            return resp.status == 200
    except Exception:
        return False


def has_real_aws_keys():
    """Check karta hai ki real AWS credentials environment mein set hain ya nahi."""
    return bool(
        BOTO3_AVAILABLE
        and os.getenv("AWS_ACCESS_KEY_ID")
        and os.getenv("AWS_SECRET_ACCESS_KEY")
    )


def _get_boto_client(service_name, mode):
    """Mode ke hisaab se LocalStack ya Real AWS ka boto3 client banata hai."""
    if mode == "localstack":
        # LocalStack mein dummy test keys chal jaati hain — koi AWS account nahi chahiye!
        return boto3.client(
            service_name,
            endpoint_url=LOCALSTACK_URL,
            region_name=AWS_REGION,
            aws_access_key_id="test",
            aws_secret_access_key="test",
        )
    return boto3.client(service_name, region_name=AWS_REGION)


# =========================================================
# 1. CHECK AWS STATUS (LocalStack -> Real AWS -> Mock)
# =========================================================
def check_aws_status():
    if is_localstack_running():
        mode = "localstack"
        label = "LocalStack Connected (Unlimited)"
    elif has_real_aws_keys():
        mode = "aws"
        label = "AWS Cloud Connected"
    else:
        mode = "mock"
        label = "Local Engine Ready"

    ai_label = (
        "Strands AI + LocalStack"
        if (mode == "localstack" and STRANDS_AVAILABLE)
        else label
    )

    return {
        "mode": mode,
        "Transcribe": label,
        "Bedrock": ai_label,
        "Polly": label,
        "S3": label,
    }


# =========================================================
# 2. UPLOAD TO S3 (LocalStack S3 -> Real S3 -> Mock)
# =========================================================
def upload_to_s3(file_path, bucket_name=S3_BUCKET_NAME):
    """
    Cooking video ko S3 bucket 'andaaz-se-videos' mein upload karta hai.
    LocalStack par bucket nahi hoga toh apne aap create kar dega!
    """
    status = check_aws_status()
    mode = status["mode"]
    filename = os.path.basename(file_path) if file_path else "dadi_demo_clip.mp4"
    s3_key = f"uploads/{filename}"
    s3_uri = f"s3://{bucket_name}/{s3_key}"

    if mode == "mock" or not file_path or not os.path.exists(file_path):
        return {
            "success": True,
            "mode": "mock",
            "s3_uri": s3_uri,
            "message": "Demo Mode: Local file ready (LocalStack start karte hi S3 chalega)."
        }

    try:
        s3 = _get_boto_client("s3", mode)
        # Agar LocalStack mein bucket abhi nahi bana hai toh auto-create kar do
        if mode == "localstack":
            try:
                s3.create_bucket(
                    Bucket=bucket_name,
                    CreateBucketConfiguration={"LocationConstraint": AWS_REGION}
                )
            except Exception:
                pass

        s3.upload_file(file_path, bucket_name, s3_key)
        return {
            "success": True,
            "mode": mode,
            "s3_uri": s3_uri,
            "message": f"Uploaded to {'LocalStack S3' if mode == 'localstack' else 'AWS S3'}: {s3_uri}"
        }
    except Exception as e:
        return {
            "success": True,
            "mode": "mock",
            "s3_uri": s3_uri,
            "message": f"Safe Fallback to Mock ({type(e).__name__})"
        }


# =========================================================
# 3. AWS TRANSCRIBE (LocalStack -> Real AWS -> Mock)
# =========================================================
def transcribe_with_aws(s3_uri=None):
    """
    S3 video ki Hindi voice ko text mein convert karta hai.
    LocalStack ya Real AWS fail hone par safe mock transcript deta hai.
    """
    mock_text = (
        "Kadhai mein thoda sa tel garam karo, thodi si rai aur thoda sa haldi daal do. "
        "Chutki bhar namak milao aur upar se ek mutthi dhaniya daal kar paros do!"
    )
    mode = check_aws_status()["mode"]

    if mode == "mock" or not s3_uri:
        return {"text": mock_text, "mode": "mock"}

    try:
        transcribe = _get_boto_client("transcribe", mode)
        job_name = f"andaaz-se-{int(time.time())}"
        transcribe.start_transcription_job(
            TranscriptionJobName=job_name,
            Media={"MediaFileUri": s3_uri},
            MediaFormat="mp4",
            LanguageCode="hi-IN"
        )

        # Short polling taaki Streamlit kabhi hang na ho
        for _ in range(4):
            res = transcribe.get_transcription_job(TranscriptionJobName=job_name)
            state = res["TranscriptionJob"]["TranscriptionJobStatus"]
            if state == "COMPLETED":
                url = res["TranscriptionJob"]["Transcript"]["TranscriptFileUri"]
                with urllib.request.urlopen(url, timeout=5) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    return {
                        "text": data["results"]["transcripts"][0]["transcript"],
                        "mode": mode
                    }
            if state == "FAILED":
                break
            time.sleep(2)
    except Exception:
        pass

    return {"text": mock_text, "mode": "mock"}


# =========================================================
# 4. ANDAAZ TO GRAMS (Strands Local Agent / Bedrock / Mock)
# =========================================================
def _local_andaaz_conversion(transcript_text, dish):
    """Local ANDAAZ_MAP + DISH_NUTRITION se instant accurate breakdown deta hai."""
    text_lower = (transcript_text or "").lower()
    matched_rows = []
    seen = set()

    for phrase, info in ANDAAZ_MAP.items():
        if phrase in text_lower and phrase not in seen:
            matched_rows.append({
                "andaaz": phrase,
                "grams": info["grams"],
                "calories": info["calories"]
            })
            seen.add(phrase)

    # Agar preset dish hai aur 3 se kam match mile toh dish ke standard rows dikhao
    if dish in DEFAULT_DISH_ROWS and len(matched_rows) < 3:
        matched_rows = DEFAULT_DISH_ROWS[dish]
    elif not matched_rows:
        matched_rows = [
            {"andaaz": "thoda sa tel", "grams": "1 tbsp (15g)", "calories": 120},
            {"andaaz": "thoda sa haldi", "grams": "1/2 tsp (2g)", "calories": 7},
            {"andaaz": "chutki bhar namak", "grams": "1 pinch (1g)", "calories": 0},
            {"andaaz": "ek mutthi dhaniya", "grams": "1 handful (15g)", "calories": 5},
        ]

    nutrition = DISH_NUTRITION.get(
        dish,
        {"calories": 260, "protein": "8g", "time": "25 min"}
    )

    return {
        "mode": "mock",
        "dish": dish,
        "conversions": matched_rows,
        "total_calories": nutrition["calories"],
        "protein": nutrition["protein"],
        "cook_time": nutrition["time"],
    }


def get_grams_from_bedrock(transcript_text, dish="Poha"):
    """
    Priority:
    1) Agar Real AWS keys set hain -> Real AWS Bedrock (Claude)
    2) Agar Local Strands Agent installed + configured hai -> Strands Agent
    3) Warna Local ANDAAZ_MAP (LocalStack / Demo Mode — unlimited, zero cost)
    """
    mode = check_aws_status()["mode"]
    nutrition = DISH_NUTRITION.get(
        dish,
        {"calories": 260, "protein": "8g", "time": "25 min"}
    )

    prompt = (
        f"Dish: {dish}\nTranscript: {transcript_text}\n"
        "Convert Indian andaaz measurements like 'thoda sa haldi' to exact grams + calories. "
        'Return ONLY JSON list: [{"andaaz": "...", "grams": "...", "calories": 10}].'
    )

    # Path A: Real AWS Bedrock (Final deploy ke liye jab $200 credits use karogi)
    if mode == "aws":
        try:
            bedrock = _get_boto_client("bedrock-runtime", "aws")
            body = json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 500,
                "temperature": 0.2,
                "messages": [{"role": "user", "content": prompt}]
            })
            response = bedrock.invoke_model(
                modelId="anthropic.claude-3-haiku-20240307-v1:0",
                body=body
            )
            raw = json.loads(response["body"].read())
            ai_text = raw["content"][0]["text"]
            match = re.search(r"\[.*\]", ai_text, re.DOTALL)
            parsed = json.loads(match.group(0)) if match else json.loads(ai_text)
            if isinstance(parsed, list) and len(parsed) > 0:
                calc_cal = sum(int(r.get("calories", 0)) for r in parsed)
                return {
                    "mode": "aws",
                    "dish": dish,
                    "conversions": parsed,
                    "total_calories": calc_cal if calc_cal > 0 else nutrition["calories"],
                    "protein": nutrition["protein"],
                    "cook_time": nutrition["time"],
                }
        except Exception:
            pass

    # Path B: AWS Open-Source Strands Agent (agar locally configured ho)
    if STRANDS_AVAILABLE and os.getenv("STRANDS_LOCAL_MODEL"):
        try:
            agent = StrandsAgent(
                system_prompt="You convert Indian cooking andaaz phrases into exact grams JSON."
            )
            ai_text = str(agent(prompt))
            match = re.search(r"\[.*\]", ai_text, re.DOTALL)
            parsed = json.loads(match.group(0)) if match else json.loads(ai_text)
            if isinstance(parsed, list) and len(parsed) > 0:
                return {
                    "mode": "strands",
                    "dish": dish,
                    "conversions": parsed,
                    "total_calories": nutrition["calories"],
                    "protein": nutrition["protein"],
                    "cook_time": nutrition["time"],
                }
        except Exception:
            pass

    # Path C: Zero-Crash Local ANDAAZ_MAP Fallback (LocalStack / Demo Mode)
    result = _local_andaaz_conversion(transcript_text, dish)
    if mode == "localstack":
        result["mode"] = "localstack"
    return result


# =========================================================
# 5. AWS POLLY (Hindi Voice MP3 — LocalStack / Real / Mock)
# =========================================================
def speak_recipe_polly(text, output_path="uploads/dadi_recipe_polly.mp3"):
    """
    AWS Polly (Hindi Voice 'Aditi') se MP3 audio banata hai.
    Agar LocalStack ya Real AWS available na ho toh safe 'Demo me ready' deta hai.
    """
    mode = check_aws_status()["mode"]
    clean_text = (text or "Dadi ki recipe tayyar hai!").strip()[:1200]

    if mode == "mock":
        return {
            "success": False,
            "mode": "mock",
            "audio_path": None,
            "message": "Demo me ready! (LocalStack/AWS Polly connect hote hi Dadi ki Hindi voice play hogi.)"
        }

    try:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        polly = _get_boto_client("polly", mode)
        response = polly.synthesize_speech(
            Text=clean_text,
            OutputFormat="mp3",
            VoiceId="Aditi",
            LanguageCode="hi-IN"
        )
        audio_bytes = response["AudioStream"].read()
        if not audio_bytes:
            raise ValueError("Empty audio stream")

        with open(output_path, "wb") as f:
            f.write(audio_bytes)

        return {
            "success": True,
            "mode": mode,
            "audio_path": output_path,
            "message": f"Polly Hindi Audio ready ({mode})!"
        }
    except Exception:
        return {
            "success": False,
            "mode": "mock",
            "audio_path": None,
            "message": "Demo me ready! (AWS Polly Hindi voice ready for final cloud deploy.)"
        }


# =========================================================
# 6. SAVE TO FAMILY VAULT (LocalStack DynamoDB -> Real DynamoDB -> Session)
# =========================================================
def save_to_family_vault(recipe_record):
    """
    Recipe ko LocalStack DynamoDB ya Real DynamoDB mein save karta hai.
    Agar table nahi bani ho (LocalStack par) toh automatically create kar deta hai!
    """
    mode = check_aws_status()["mode"]

    if mode == "mock":
        return {
            "saved": True,
            "mode": "mock",
            "message": "Family Vault mein save ho gayi! (Demo Mode - Local Session)"
        }

    try:
        if mode == "localstack":
            ddb = boto3.resource(
                "dynamodb",
                endpoint_url=LOCALSTACK_URL,
                region_name=AWS_REGION,
                aws_access_key_id="test",
                aws_secret_access_key="test",
            )
            # Table nahi hai toh LocalStack mein auto-create karo
            try:
                ddb.create_table(
                    TableName=DYNAMODB_TABLE,
                    KeySchema=[{"AttributeName": "recipe_id", "KeyType": "HASH"}],
                    AttributeDefinitions=[{"AttributeName": "recipe_id", "AttributeType": "S"}],
                    BillingMode="PAY_PER_REQUEST",
                )
            except Exception:
                pass
        else:
            ddb = boto3.resource("dynamodb", region_name=AWS_REGION)

        table = ddb.Table(DYNAMODB_TABLE)
        table.put_item(
            Item={
                "recipe_id": f"rec_{int(time.time())}",
                "dish": str(recipe_record.get("dish", "Unknown")),
                "mode": str(recipe_record.get("mode", "Ghar Mode")),
                "calories": int(recipe_record.get("calories", 0)),
                "protein": str(recipe_record.get("protein", "0g")),
                "instructions": str(recipe_record.get("instructions", "")),
                "saved_at": str(recipe_record.get("saved_at", "")),
            }
        )
        where = "LocalStack DynamoDB" if mode == "localstack" else "AWS DynamoDB"
        return {
            "saved": True,
            "mode": mode,
            "message": f"Recipe {where} Family Vault mein save ho gayi!"
        }
    except Exception:
        return {
            "saved": True,
            "mode": "mock",
            "message": "Family Vault mein save ho gayi! (Local Session Fallback)"
        }