"""
deploy_watson.py
-----------------
Optional cloud-deployment step: pushes the trained model to an IBM
Cloud Watson Machine Learning (WML) instance so it can be called as a
scalable, real-time REST API.

You need an IBM Cloud account with a Watson Machine Learning service
instance and API key. Fill in the credentials below (or better, load
them from environment variables) before running this script.

Docs: https://ibm.github.io/watson-machine-learning-sdk/
"""

import os
import pickle

from ibm_watson_machine_learning import APIClient

# ---- 1. Fill in your IBM Cloud credentials -----------------------
WML_CREDENTIALS = {
    "url": os.environ.get("WML_URL", "https://us-south.ml.cloud.ibm.com"),
    "apikey": os.environ.get("WML_API_KEY", "<YOUR_IBM_CLOUD_API_KEY>"),
}
SPACE_ID = os.environ.get("WML_SPACE_ID", "<YOUR_DEPLOYMENT_SPACE_ID>")

# ---- 2. Load the locally trained model ----------------------------
with open("model.pkl", "rb") as f:
    model = pickle.load(f)

# ---- 3. Connect and set the deployment space -----------------------
client = APIClient(WML_CREDENTIALS)
client.set.default_space(SPACE_ID)

# ---- 4. Store the model in the Watson repository --------------------
sw_spec_uid = client.software_specifications.get_uid_by_name("runtime-23.1-py3.10")

metadata = {
    client.repository.ModelMetaNames.NAME: "credit-card-approval-model",
    client.repository.ModelMetaNames.TYPE: "scikit-learn_1.1",
    client.repository.ModelMetaNames.SOFTWARE_SPEC_UID: sw_spec_uid,
}

stored_model = client.repository.store_model(model=model, meta_props=metadata)
model_uid = client.repository.get_model_id(stored_model)
print("Model stored in Watson ML with ID:", model_uid)

# ---- 5. Create an online deployment ---------------------------------
deployment_metadata = {
    client.deployments.ConfigurationMetaNames.NAME: "credit-card-approval-deployment",
    client.deployments.ConfigurationMetaNames.ONLINE: {},
}

deployment = client.deployments.create(model_uid, meta_props=deployment_metadata)
deployment_uid = client.deployments.get_id(deployment)
print("Deployment created with ID:", deployment_uid)
print("Scoring endpoint:", client.deployments.get_scoring_href(deployment))
