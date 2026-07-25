from app import create_app, db

app = create_app("development")


@app.cli.command("init-db")
def init_db():
    """flask --app run init-db  ->  create all tables in instance/app.db"""
    with app.app_context():
        db.create_all()
    print("Database initialized.")


if __name__ == "__main__":
    app.run(debug=True)
