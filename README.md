# Algo Daily

A collection of programming projects and exercises covering algorithms, artificial intelligence, cybersecurity, computer networks, and mathematics for AI — written primarily in Python.

## Repository Structure

```
Algo_daily/
├── Ijod_mahsullari/        # Creative works & algorithm challenges
├── KT/                     # Computer Networks (Kompyuter Tarmoqlari)
├── Kiberxavsizlik/         # Cybersecurity
├── Suniy_intellekt_asoslari/ # Fundamentals of Artificial Intelligence
└── math_for_ai/            # Mathematics for AI
```

## Folders

### Ijod_mahsullari (Creative Works)
Algorithm practice problems including:
- Binary search
- Two-sum problem
- Array manipulation (move zeroes, rotate array)
- Sorted squared array
- Tournament winner
- Pascal's triangle

### KT (Computer Networks)
Networking and media tools:
- TCP client/server implementation using Python sockets
- YouTube video downloader (`yt-dlp`)
- Video player utility

### Kiberxavsizlik (Cybersecurity)
Cryptographic algorithms and security labs:
- **Caesar cipher** — encryption and decryption
- **Atbash cipher**
- **Vigenere cipher**
- **RSA** — public-key cryptography
- **Diffie-Hellman** — key exchange protocol
- **Digital signatures** (RSA-based ERI lab)
- Firewall practical exercises

### Suniy_intellekt_asoslari (AI Fundamentals)
Core AI/ML algorithms built from scratch:
- **Perceptron** — single-layer neural network with sigmoid activation
- **KNN (K-Nearest Neighbors)** — from scratch with Euclidean, Manhattan, and Chebyshev distance metrics
- **Cellular automaton**
- **Rule-based system**
- Iris dataset classification

### math_for_ai (Mathematics for AI)
Mathematical foundations for machine learning:
- **Gradient Descent** — linear regression training loop
- **K-Means Clustering** — full implementation with visualization
- **Linear Regression**
- **Statistics** fundamentals
- Matrix operations

## Tech Stack

- **Language:** Python 3
- **Libraries:** NumPy, Matplotlib, Pandas, scikit-learn, yt-dlp
- **Tools:** Jupyter Notebooks, VS Code

## Getting Started

```bash
# Clone the repository
git clone https://github.com/Doston-ai/Algo_daily.git
cd Algo_daily

# (Optional) Create a virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Install dependencies
pip install numpy matplotlib pandas scikit-learn yt-dlp
```

## Usage

Each folder contains standalone scripts that can be run directly:

```bash
python Suniy_intellekt_asoslari/knn_from_skratch.py
python math_for_ai/gradient_descend.py
python Kiberxavsizlik/Sezar.py
```

Jupyter notebooks (`.ipynb` files) can be opened with:
```bash
jupyter notebook
```

## Author

**Doston** — [GitHub](https://github.com/Doston-ai)

## License

This project is for educational purposes.
