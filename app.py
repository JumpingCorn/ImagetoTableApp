#pip install streamlit streamlit_paste_button easyocr numpy pandas
import streamlit as st
from streamlit_paste_button import paste_image_button

st.set_page_config(page_title = "Image to Table App")
st.title("Image to Table App")
#st.write("This app allows users to upload an image to extract data and view in a table.")
st.title("Input")
st.write("\n Step 1: Hover your mouse cursor over an image or screenshot.\
        \n Step 2: Right-click and select 'Copy' or 'Copy Image' from the drop-down menu.\
        \n Step 3: Click the 'Attach Image' button below. "
)

default_image_path = "default_image.png"

#Attach Image / Screenshot - 1
paste_img = paste_image_button(
    label = "Attach Image",
    background_color = "#4CAF50",
    hover_background_color = "#45a049",
    errors = "raise"
)

if paste_img.image_data is not None:
    #Display Image
    st.image(paste_img.image_data)
else:
    st.image(default_image_path, caption = "DEFAULT IMAGE")

#Setup Image to Excel OCR - 2
import easyocr
import numpy as np
import pandas as pd

@st.cache_resource
def load_reader():
    return easyocr.Reader(['en'])

reader = load_reader()

if paste_img.image_data is not None:
    img = paste_img.image_data
    img_array = np.array(img)

    #Run OCR
    results = reader.readtext(img_array) # input must be string(file path or url), bytes or numpy array
else:
    #Run OCR
    results = reader.readtext(default_image_path)

#Sort Data - 3
data = []
for (bbox, text, conf) in results:
    #bbox = 4 corner points
    top_left_y = bbox[0][1]
    top_left_x = bbox[0][0]
    data.append((top_left_y, top_left_x, text))

# Sort by Y first (rows), then X (columns)
data.sort()

#Group into rows (tolerance-based)
rows = []
current_row = []
last_y = None
y_threshold = 15

for y, x, text in data:
    if last_y is None or abs(y - last_y) < y_threshold:
        current_row.append((x, text))
    else:
        #sort row by x
        current_row.sort()
        rows.append([t for _, t in current_row])
        current_row = [(x, text)]
    last_y = y

#append last row
if current_row:
    current_row.sort()
    rows.append([t for _, t in current_row])

#Convert to DataFrame - 4
df = pd.DataFrame(rows)

#Save data to Streamlit table - 5
#st.write("")
st.title("Output")
#st.dataframe(df)

df_with_column_index = df.reset_index(names="")
st.table(df_with_column_index)

st.write("")
st.write("")
st.write("NOTE: The OCR implemention in this app is very basic. It was \
         primarily created to extract data from images or screenshots of \
         data tables. It works best when the image is clear and zoomed in \
         to the max, the data is single-line, not widely spaced, uses \
         letters or numbers only and the text size is large.")