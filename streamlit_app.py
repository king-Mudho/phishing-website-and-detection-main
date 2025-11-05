import streamlit as st
import joblib
import re ,  requests
import nltk
from nltk.corpus import stopwords
from nltk.stem.porter import PorterStemmer
from sklearn.feature_extraction.text import CountVectorizer

# Load the model and the CountVectorizer
classifier = joblib.load('gaussian_nb_model.pkl')
cv = joblib.load('count_vectorizer.pkl')  # Make sure to save and load the CountVectorizer too

# Ensure NLTK stopwords are downloaded
nltk.download('stopwords')
stop_words = set(stopwords.words('english'))

def extract_url(text):
    # Regex pattern to match URLs
    url_pattern = re.compile(r'https?://[^\s]+')
    # Find all URLs in the given text
    urls = re.findall(url_pattern, text)
    return urls

# Function to preprocess the email text
def preprocess_email(email_text):
    ps = PorterStemmer()
    email = re.sub('[^a-zA-Z]', ' ', email_text)
    email = email.lower()
    email = email.split()
    email = [ps.stem(word) for word in email if word not in stop_words]
    email = ' '.join(email)
    return email

# Function to make a prediction on a new email string
def predict_email(email_text):
    # Preprocess the input email text
    new_email = email_text.lower()
    if "https" in new_email :
        urls = extract_url(new_email)
        for url in urls :
            try :
                requests.get(url)
                prediction = 0
            except Exception as e : 
                prediction=1
                break
    elif ("http" in new_email and "https" not  in new_email)  :
        prediction = 1
    else :
        # prediction = predict_email(new_email)
        prediction = 0
    return prediction

# Streamlit app
def main():
    st.title("Email Safety Predictor")
    st.write("Enter the text of the email to predict if it's safe or not.")

    # Input text area for the user to input the email text
    email_text = st.text_area("Enter the email text here:", "")

    # Predict button
    if st.button("Predict"):
        if email_text.strip() == "":
            st.warning("Please enter some text.")
        else:
            # Make prediction
            prediction = predict_email(email_text)
            if prediction == 0:
                st.success("Safe email!")
            else:
                st.error("Potentially unsafe email!")

if __name__ == "__main__":
    main()
