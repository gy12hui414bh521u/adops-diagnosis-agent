# 1. 创建项目文件夹
mkdir project4-ad-optimize
cd myproject

# 2. 创建虚拟环境
python -m venv venv
# 或 conda create -n myproject python=3.9

# 3. 初始化 Git
git init

# 4. 创建 .gitignore，排除虚拟环境
echo "venv/" >> .gitignore
echo "__pycache__/" >> .gitignore
echo "*.pyc" >> .gitignore

# 5. 正常提交代码
git add .
git commit -m "Initial commit"