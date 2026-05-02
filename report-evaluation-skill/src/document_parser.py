import os
import pdfplumber
from pathlib import Path
from typing import List, Dict, Union


class DocumentParser:
    def __init__(self):
        self.supported_extensions = ['.pdf', '.txt']

    def parse_pdf(self, file_path: str) -> Dict[str, Union[str, List[str]]]:
        pages_text = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    pages_text.append(text)
        
        full_text = '\n\n'.join(pages_text)
        return {
            'file_path': file_path,
            'file_type': 'pdf',
            'page_count': len(pages_text),
            'pages': pages_text,
            'full_text': full_text
        }

    def parse_txt(self, file_path: str) -> Dict[str, Union[str, List[str]]]:
        encodings = ['utf-8', 'gbk', 'gb2312', 'utf-16', 'latin-1']
        text = None
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    text = f.read()
                break
            except UnicodeDecodeError:
                continue
        
        if text is None:
            raise ValueError(f"无法解码文件: {file_path}，尝试的编码: {encodings}")
        
        return {
            'file_path': file_path,
            'file_type': 'txt',
            'page_count': 1,
            'pages': [text],
            'full_text': text
        }

    def parse_document(self, file_path: str) -> Dict[str, Union[str, List[str]]]:
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext == '.pdf':
            return self.parse_pdf(file_path)
        elif file_ext == '.txt':
            return self.parse_txt(file_path)
        else:
            raise ValueError(f"不支持的文件类型: {file_ext}，支持的类型: {self.supported_extensions}")

    def parse_directory(self, directory_path: str) -> List[Dict[str, Union[str, List[str]]]]:
        results = []
        directory = Path(directory_path)
        
        if not directory.exists():
            raise ValueError(f"目录不存在: {directory_path}")
        
        for file_path in directory.iterdir():
            if file_path.is_file() and file_path.suffix.lower() in self.supported_extensions:
                try:
                    result = self.parse_document(str(file_path))
                    results.append(result)
                except Exception as e:
                    print(f"解析文件 {file_path} 时出错: {e}")
        
        return results

    def save_text_to_file(self, text: str, output_path: str):
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text)


def main():
    parser = DocumentParser()
    
    test_dir = Path(__file__).parent.parent.parent
    
    report_dir = test_dir / 'report'
    extracted_dir = test_dir / 'extracted_texts'
    
    if report_dir.exists():
        print(f"正在解析目录: {report_dir}")
        results = parser.parse_directory(str(report_dir))
        
        if not extracted_dir.exists():
            extracted_dir.mkdir()
        
        for result in results:
            output_file = extracted_dir / f"{Path(result['file_path']).stem}_extracted.txt"
            parser.save_text_to_file(result['full_text'], str(output_file))
            print(f"已解析并保存: {output_file}")
    else:
        print(f"测试目录不存在: {report_dir}")
        print("请在项目根目录下创建 report 目录并放入测试文档")


if __name__ == "__main__":
    main()
