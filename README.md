# Email Client Project

This project is an email client designed to manage and send marketing email campaigns using AWS services. It is structured in a modular format, allowing for easy maintenance and potential future expansion into microservices.

## Project Structure

```
email-client
├── src
│   ├── __init__.py
│   ├── main.py
│   ├── config
│   │   └── settings.py
│   ├── email_service
│   │   ├── __init__.py
│   │   ├── sender.py
│   │   ├── templates.py
│   │   └── utils.py
│   ├── s3_service
│   │   ├── __init__.py
│   │   ├── client.py
│   │   └── file_manager.py
│   ├── campaign
│   │   ├── __init__.py
│   │   └── processor.py
│   └── types
│       └── index.py
├── requirements.txt
├── README.md
```

## Features

- **Email Sending**: Send personalized emails using HTML and plain text templates.
- **S3 Integration**: Upload and manage email templates and recipient lists in AWS S3.
- **Campaign Management**: Process email campaigns by reading recipient data and sending emails in bulk.

## Setup Instructions

1. **Clone the Repository**:
   ```
   git clone <repository-url>
   cd email-client
   ```

2. **Install Dependencies**:
   Ensure you have Python and pip installed. Then run:
   ```
   pip install -r requirements.txt
   ```

3. **Configure Settings**:
   Update the `src/config/settings.py` file with your AWS credentials and email server settings.

4. **Run the Application**:
   Execute the main application:
   ```
   python src/main.py
   ```

## Usage

- Place your recipient CSV files in the designated S3 bucket.
- Create email templates and upload them to S3.
- Trigger the email campaign processing through the main application.

## Contribution Guidelines

Contributions are welcome! Please follow these steps:

1. Fork the repository.
2. Create a new branch for your feature or bug fix.
3. Make your changes and commit them.
4. Push your branch and create a pull request.

## License

This project is licensed under the MIT License. See the LICENSE file for more details.