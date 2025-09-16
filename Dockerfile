# Use AWS Lambda Python runtime as the base image
FROM public.ecr.aws/lambda/python:3.9

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install -r requirements.txt --target "${LAMBDA_TASK_ROOT}"

# Copy the application code into the container
COPY src/ ${LAMBDA_TASK_ROOT}/src/

# Set the working directory to the src folder
WORKDIR ${LAMBDA_TASK_ROOT}/src

# Add src to the Python path
ENV PYTHONPATH="${PYTHONPATH}:${LAMBDA_TASK_ROOT}/src"

# Set the Lambda handler (module.function)
# Points to handler() in src/main.py
CMD ["main.handler"]
